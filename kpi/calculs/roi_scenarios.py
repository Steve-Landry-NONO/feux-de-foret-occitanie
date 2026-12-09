"""Simulation pédagogique SDIS 31 : toutes les valeurs monétaires sont hypothétiques."""
from decimal import Decimal as D
SCENARIOS = [
    ("Prudent",15,4,8,9,"0.25",9000,4000,("0.5","0.75","1")),
    ("Central",41,4,8,10,"0.6",7000,3000,("0.5","0.8","1")),
    ("Optimiste",64,6,8,13,"0.85",5500,2500,("0.75","1","1")),
]
def calculate(s):
    name,days,agents,hours,rate,fraction,initial,annual,ramp=s
    mature=D(days*agents*hours*rate)*D(fraction)
    cumulative=-D(initial)
    rows=[]
    for year,m in enumerate(ramp,2027):
        benefit=mature*D(m)
        net=benefit-D(annual)
        cumulative+=net
        rows.append((year,benefit,net,cumulative))
    cost=D(initial+len(ramp)*annual)
    benefit=sum(row[1] for row in rows)
    return cost,benefit,(benefit-cost)/cost,rows
if __name__=="__main__":
    for s in SCENARIOS:
        cost,benefit,roi,rows=calculate(s)
        print(s[0],cost,benefit,roi,rows)
    cost,benefit,roi,rows=calculate(SCENARIOS[1])
    assert cost==D("16000") and benefit==D("18105.60")
    assert roi==D("0.1316") and rows[-1][-1]==D("2105.60")
    print("fraction critique",D("0.6")*cost/benefit)
