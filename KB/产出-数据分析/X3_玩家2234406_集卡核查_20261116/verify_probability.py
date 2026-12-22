"""Independent analytic/inclusion-exclusion check of the finite-state calculation."""
import decimal,math,json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
decimal.getcontext().prec=65
D=decimal.Decimal; one=D(1)
full=D(0)
for a in range(33):
    x=D(a)/32
    for b in range(14):
        y=D(b)/13
        for c in range(7):
            z=D(c)/6
            for d in range(4):
                w=D(d)/3
                p=(one-x)**35*(one-y)**16*(one-z)**5*(one-w)**3
                p*= (one-D('.8')*x-D('.2')*y)**16
                p*= (one-D('.7')*x-D('.22')*y-D('.08')*z)**10
                p*= (one-D('.6')*x-D('.25')*y-D('.1')*z-D('.05')*w)**6
                full+=(-1)**(a+b+c+d)*math.comb(32,a)*math.comb(13,b)*math.comb(6,c)*math.comb(3,d)*p
expected=(32*(1-(1-1/32)**35*(1-.8/32)**16*(1-.7/32)**10*(1-.6/32)**6)
          +13*(1-(1-1/13)**16*(1-.2/13)**16*(1-.22/13)**10*(1-.25/13)**6)
          +6*(1-(1-1/6)**5*(1-.08/6)**10*(1-.1/6)**6)
          +3*(1-(1-1/3)**3*(1-.05/3)**6))
P=Path(__file__).resolve().parent
original=json.loads((P/'expectation_comparison.json').read_text(encoding='utf-8'))['iid_original_model']
assert abs(float(full)-original['full_probability'])<1e-15
assert abs(expected-original['expected_unique'])<1e-10
result=dict(passed=True,independent_method='65-digit inclusion-exclusion and analytic expected distinct cards',full_probability=str(full),expected_unique=expected)
(P/'probability_independent_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
