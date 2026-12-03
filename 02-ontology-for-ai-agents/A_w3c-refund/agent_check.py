"""Check an AI agent's proposed refund against the ontology BEFORE it runs."""
import sys
from rdflib import Graph, Namespace, Literal, XSD, RDF, SH
from pyshacl import validate

EX = Namespace("http://example.org/shop#")
rules = Graph().parse("rules.ttl")

def propose_refund(data: Graph, refund_id: str, order_id: str, amount: str):
    trial = Graph() + data                      # copy: test on a sandbox
    r = EX[refund_id]
    trial.add((r, RDF.type, EX.Refund))
    trial.add((r, EX.refundOf, EX[order_id]))
    trial.add((r, EX.amount, Literal(amount, datatype=XSD.decimal)))
    ok, report, _ = validate(trial, shacl_graph=rules, ont_graph=Graph().parse("shop.ttl"))
    if ok:
        print(f"ALLOW  {refund_id}: refund {amount} on {order_id}")
        return trial                            # commit
    msgs = sorted({str(m) for m in report.objects(None, SH.resultMessage)})
    print(f"BLOCK  {refund_id}: refund {amount} on {order_id} -> {'; '.join(msgs)}")
    return data                                 # nothing changes

data = Graph().parse("orders.ttl")
data = propose_refund(data, "refundB", "order1001", "59.90")   # same order again
data = propose_refund(data, "refundC", "order1002", "500.00")  # more than it cost
data = propose_refund(data, "refundD", "order1002", "40.00")   # fine
