# DV-1 초안 계산: 국내 배당·이자만 있는 사람(다른 소득 없음·직장인은 급여 외 금융소득만), 연 금융소득별 세금(15.4%)과 배당 때문에 더 내는 건보료(연)
# 근거: law/r44.txt(1천만 이하 합산 안 함·직장 보수 외 100%), law/e41.txt④(2천만), l71.txt(지역 ÷12), 요율 2027 건보 7.19%·장기요양 0.9994%(10/30 위원회 의결, 시행령 공포 확인 안 함)
# 뺀 것: 지역 재산분, 2천만 초과 종합과세 추가 세금(다른 소득에 따라 다름), 상·하한
R, L, FLOOR = 0.0719, 0.009994/0.0719, 20160  # FLOOR=2026 월 하한(D-1 확인), 2027 값 확인 안 함. 지역은 원래 하한을 내므로 뺀다
def prem(monthly): h = monthly*R; return h*(1+L)*12
rows = []
for f in [500e4, 1000e4, 1001e4, 1500e4, 2000e4, 2001e4, 3000e4]:
    tax = f*0.154
    job = prem(max(0, f-2000e4)/12) if f > 1000e4 else 0
    full = prem(f/12) if f > 1000e4 else 0
    loc = full - FLOOR*(1+L)*12 if f > 1000e4 else 0
    dep = full if f > 2000e4 else 0
    rows.append((f, tax, job, loc, dep))
    print(f"{f/1e4:>6,.0f}만 | 세금 {tax/1e4:7.1f}만 | 직장 +{job/1e4:6.1f} → 남음 {(f-tax-job)/1e4:7.1f} | 지역 +{loc/1e4:6.1f} → 남음 {(f-tax-loc)/1e4:7.1f} | 피부양자(과표 5.4억 이하) +{dep/1e4:6.1f} → 남음 {(f-tax-dep)/1e4:7.1f}")
