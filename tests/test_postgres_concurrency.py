"""Recette PostgreSQL multi-connexion des promotions concurrentes DW-FINAL-02.

Le test nécessite DATABASE_URL et psycopg2-binary. Il crée des fixtures isolées,
ouvre deux transactions concurrentes et vérifie que la seconde promotion qui
chevauche la première est rejetée après attente du verrou advisory.
"""
import os
import threading
import time
import unittest
import uuid


class TestPromotionsConcurrentesPostgres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get("DATABASE_URL"):
            raise unittest.SkipTest("DATABASE_URL absent : test multi-connexion réservé à PostgreSQL")
        try:
            import psycopg2  # noqa: F401
        except ImportError as exc:
            raise unittest.SkipTest("psycopg2-binary absent : test multi-connexion réservé à PostgreSQL") from exc

    def test_deux_connexions_ne_peuvent_pas_promouvoir_des_scopes_chevauchants(self):
        import psycopg2

        dsn = os.environ["DATABASE_URL"]
        suffix = uuid.uuid4().hex[:12]
        source_code = "MDF_ARCHIVES_OCCITANIE"
        source_sk = None
        created_source = False
        created_department = False
        extraction_a = None
        extraction_b = None
        department_sk = None
        journal_ids = []
        conn_setup = psycopg2.connect(dsn, application_name="dw-final-concurrency-setup")
        conn_setup.autocommit = False
        try:
            with conn_setup.cursor() as cur:
                cur.execute("SELECT source_sk FROM dw.dim_source WHERE source_code = %s", (source_code,))
                row = cur.fetchone()
                if row:
                    source_sk = row[0]
                else:
                    cur.execute(
                        "INSERT INTO dw.dim_source(source_code, source_name) VALUES (%s, %s) RETURNING source_sk",
                        (source_code, "Fixture concurrence DW-FINAL-02"),
                    )
                    source_sk = cur.fetchone()[0]
                    created_source = True

                cur.execute(
                    "SELECT departement_sk FROM dw.dim_departement "
                    "WHERE code_departement = '31' AND valid_to IS NULL ORDER BY valid_from DESC LIMIT 1"
                )
                row = cur.fetchone()
                if row:
                    department_sk = row[0]
                else:
                    cur.execute(
                        """INSERT INTO dw.dim_departement
                           (code_departement, libelle, code_region, valid_from, valid_to,
                            is_current, validity_evidence, validity_source)
                           VALUES ('31', 'Haute-Garonne fixture concurrence', '76',
                                   DATE '2020-01-01', NULL, TRUE,
                                   'official_reference', 'fixture://dw-final-02-concurrency')
                           RETURNING departement_sk"""
                    )
                    department_sk = cur.fetchone()[0]
                    created_department = True

                for label, scope_char, sha_char in (("a", "a", "b"), ("b", "c", "d")):
                    cur.execute(
                        """INSERT INTO dw.dim_extraction
                           (source_sk, source_year, scope_hash, file_sha256, source_uri,
                            extracted_at, parser_version, completeness_status, tls_status)
                           VALUES (%s, 2090, %s, %s, %s, now(), 'dw-final-02', 'complete', 'not_applicable')
                           RETURNING extraction_sk""",
                        (source_sk, scope_char * 64, sha_char * 64, f"fixture://dw-final-02/{suffix}/{label}"),
                    )
                    extraction = cur.fetchone()[0]
                    if label == "a":
                        extraction_a = extraction
                    else:
                        extraction_b = extraction

                    cur.execute(
                        "SELECT infra.begin_load(%s, 'dw.f_prevision_danger', %s, 'dw-final-02', 0)",
                        (extraction, sha_char * 64),
                    )
                    journal = cur.fetchone()[0]
                    journal_ids.append(journal)
                    cur.execute("SELECT infra.finish_load(%s, 0, 0, 0, 0)", (journal,))

                    cur.execute(
                        """INSERT INTO dw.f_source_coverage
                           (extraction_sk, source_sk, source_year, departement_sk,
                            coverage_period, coverage_status, evidence)
                           VALUES (%s, %s, 2024, %s,
                                   daterange(DATE '2024-01-01', DATE '2025-01-01', '[)'),
                                   'complete', jsonb_build_object('fixture', true, 'scope', %s))""",
                        (extraction, source_sk, department_sk, label),
                    )
            conn_setup.commit()
        except Exception:
            conn_setup.rollback()
            raise
        finally:
            conn_setup.close()

        first_inserted = threading.Event()
        second_started = threading.Event()
        release_first = threading.Event()
        first_result = {}
        second_result = {}
        second_pid = {}

        def first_transaction():
            conn = psycopg2.connect(dsn, application_name="dw-final-concurrency-first")
            try:
                with conn.cursor() as cur:
                    cur.execute("BEGIN")
                    cur.execute("SELECT dw.lock_reference_source_scope(%s)", (source_sk,))
                    cur.execute(
                        """INSERT INTO dw.dim_extraction_reference
                           (source_sk, source_year, scope_hash, extraction_sk)
                           SELECT source_sk, source_year, scope_hash, extraction_sk
                           FROM dw.dim_extraction WHERE extraction_sk = %s""",
                        (extraction_a,),
                    )
                first_inserted.set()
                if not release_first.wait(15):
                    raise TimeoutError("La seconde connexion n'a pas démarré à temps")
                conn.commit()
            except Exception as exc:
                conn.rollback()
                first_result["error"] = repr(exc)
            finally:
                conn.close()

        def second_transaction():
            conn = psycopg2.connect(dsn, application_name="dw-final-concurrency-second")
            try:
                with conn.cursor() as cur:
                    cur.execute("BEGIN")
                    cur.execute("SELECT pg_backend_pid()")
                    second_pid["pid"] = cur.fetchone()[0]
                second_started.set()
                try:
                    with conn.cursor() as cur:
                        # Le trigger 017 doit attendre le verrou détenu par la première session.
                        cur.execute(
                            """INSERT INTO dw.dim_extraction_reference
                               (source_sk, source_year, scope_hash, extraction_sk)
                               SELECT source_sk, source_year, scope_hash, extraction_sk
                               FROM dw.dim_extraction WHERE extraction_sk = %s""",
                            (extraction_b,),
                        )
                    conn.commit()
                    second_result["outcome"] = "accepted"
                except psycopg2.Error as exc:
                    conn.rollback()
                    second_result["sqlstate"] = exc.pgcode
                    second_result["message"] = str(exc).splitlines()[0]
            finally:
                conn.close()

        thread_a = threading.Thread(target=first_transaction, daemon=True)
        thread_b = threading.Thread(target=second_transaction, daemon=True)
        observer = None
        try:
            thread_a.start()
            self.assertTrue(first_inserted.wait(10), "La première promotion n'a pas acquis son verrou")
            thread_b.start()
            self.assertTrue(second_started.wait(10), "La seconde connexion n'a pas démarré")

            observer = psycopg2.connect(dsn, application_name="dw-final-concurrency-observer")
            deadline = time.monotonic() + 10
            observed_lock_wait = False
            while time.monotonic() < deadline:
                with observer.cursor() as cur:
                    cur.execute(
                        """SELECT wait_event_type
                           FROM pg_stat_activity
                           WHERE pid = %s""",
                        (second_pid["pid"],),
                    )
                    row = cur.fetchone()
                if row and row[0] == "Lock":
                    observed_lock_wait = True
                    break
                time.sleep(0.05)
            self.assertTrue(observed_lock_wait, "La seconde session n'a pas été observée en attente du verrou")

            release_first.set()
            thread_a.join(10)
            thread_b.join(10)
            self.assertFalse(thread_a.is_alive(), "La première transaction n'a pas terminé")
            self.assertFalse(thread_b.is_alive(), "La seconde transaction n'a pas terminé")
            self.assertIsNone(first_result.get("error"), first_result.get("error"))
            self.assertEqual(second_result.get("sqlstate"), "23P01", second_result.get("message"))
        finally:
            release_first.set()
            if observer is not None:
                observer.close()
            thread_a.join(2)
            thread_b.join(2)

            cleanup = psycopg2.connect(dsn, application_name="dw-final-concurrency-cleanup")
            try:
                with cleanup.cursor() as cur:
                    cur.execute("DELETE FROM dw.dim_extraction_reference WHERE source_sk = %s", (source_sk,))
                    cur.execute("DELETE FROM dw.f_source_coverage WHERE source_sk = %s", (source_sk,))
                    cur.execute("DELETE FROM infra.load_journal WHERE extraction_sk IN (%s, %s)",
                                (extraction_a, extraction_b))
                    cur.execute("DELETE FROM dw.dim_extraction WHERE extraction_sk IN (%s, %s)",
                                (extraction_a, extraction_b))
                    if created_department:
                        cur.execute("DELETE FROM dw.dim_departement WHERE departement_sk = %s", (department_sk,))
                    if created_source:
                        cur.execute("DELETE FROM dw.dim_source WHERE source_sk = %s", (source_sk,))
                cleanup.commit()
            except Exception:
                cleanup.rollback()
                raise
            finally:
                cleanup.close()


if __name__ == "__main__":
    unittest.main()
