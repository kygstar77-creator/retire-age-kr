exec(open('calc.py',encoding='utf-8').read().split("a,b=days[0]")[0])
a,b=days[0],days[-1]
# 보수 차이만 있었다면: QQQ 경로에 날마다 보수 차이(연 0.05%p, 2025-12-22부터 0.03%p)를 더함
f=1.0
for d in days[1:]:
    f*= 1+(0.0005 if d<'2025-12-22' else 0.0003)/252
tq=tr(Q,Qd,a,b); tm=tr(M,Md,a,b)
exp=1e8*(1+tq)*(f-1)
print('보수 차이만으로 기대 QQQM 더 남음',round(exp),'실제',round(1e8*(tm-tq)),'배',round(1e8*(tm-tq)/exp,2))
# 2024 공식 대조
print('QQQ 2024',f"{tr(Q,Qd,'2023-12-29','2024-12-31')*100:.2f}",'QQQM 2024',f"{tr(M,Md,'2023-12-29','2024-12-31')*100:.2f}")
# 연도별 QQQM 앞선 해 수
