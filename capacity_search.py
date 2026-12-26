"""Discrete two-stage production flow and capacity sweep."""

def flow(arrivals,first,second):
    a=b=finished=0; max_wip=0
    timeline=[]
    for tick,count in enumerate(arrivals):
        a+=count
        moved=min(a,first); a-=moved; b+=moved
        completed=min(b,second); b-=completed; finished+=completed
        max_wip=max(max_wip,a+b)
        timeline.append({"tick":tick,"wip":a+b,"finished":finished})
    return {"finished":finished,"pending":a+b,"peak_wip":max_wip,"timeline":timeline}
def analyze(data):
    rows=[]
    for s in data["scenarios"]:
        rows.append({"id":s["id"],**flow(data["arrivals"],s["stage_a"],s["stage_b"])})
    return {"scenarios":rows,"best":max(rows,key=lambda r:(r["finished"],-r["peak_wip"]))["id"] if rows else None}
