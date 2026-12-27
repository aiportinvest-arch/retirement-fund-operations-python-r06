# 기금형 퇴직연금, 실무 시스템 운용 매뉴얼 — 파이썬 코드판(퇴직연금 6권)의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 이 책으로 기금을 굴리는 순서 | ch01_replay.py, ch01_todo.py |
| `ch02/` | 2장 3유형 한눈에와 맡은 기금 고르기 | ch02_bp.py, ch02_license.py |
| `ch03/` | 3장 설립과 규모 손익분기 | ch03_feebp.py, ch03_setup.py |
| `ch04/` | 4장 투자정책서 쓰고 봉인하기 | ch04_hash.py, ch04_round.py |
| `ch05/` | 5장 위험 한도 정하기 | ch05_frontier.py, ch05_screen.py |
| `ch06/` | 6장 포트폴리오 재생기로 구성 점검 | ch06_mini.py, ch06_screen.py |
| `ch07/` | 7장 구현 비용: 재조정·보수·환헤지·금리 | ch07_bond.py, ch07_rebal.py |
| `ch08/` | 8장 대체자산 칸: 약정·상한·유형 배분 | ch08_metrics.py, ch08_pace.py |
| `ch09/` | 9장 가입자 적립 경로와 목표일 경로·유동성 사다리: 디폴트 상품 설계 | ch09_member.py, ch09_rules.py |
| `ch10/` | 10장 금융기관 개방형 운용 | ch10_cons.py, ch10_opt.py |
| `ch11/` | 11장 연합형 운용 | ch11_adjust.py, ch11_union.py |
| `ch12/` | 12장 공공기관 개방형 운용 | ch12_breach.py, ch12_road.py |
| `ch13/` | 13장 다기관 맞춤 자문(OCIO) | ch13_filter.py, ch13_real.py |
| `ch14/` | 14장 운용사 감시와 성과 귀속 | ch14_brinson.py, ch14_watch.py |
| `ch15/` | 15장 한도·중복·수수료·교체 비용과 후보 비교 | ch15_cost.py, ch15_real.py |
| `ch16/` | 16장 위기 지표와 낙폭 | ch16_real.py, ch16_stage.py |
| `ch17/` | 17장 유동성·환매·단계 연동 전술 | ch17_order.py, ch17_screen.py |
| `ch18/` | 18장 지급 현금흐름과 적립비율 | ch18_cohort.py, ch18_screen.py |
| `ch19/` | 19장 금리 헤지와 부채 민감도 | ch19_hedge.py, ch19_screen.py |
| `ch20/` | 20장 인출·연금화·가입자 이동·부담금 | ch20_payout.py, ch20_screen.py |
| `ch21/` | 21장 성과 보고와 사모 성과 지표 | ch21_returns.py, ch21_water.py |
| `ch22/` | 22장 분기 공시 보고서 만들기: 성과·비용·위험 | ch22_cost.py, ch22_risk.py |
| `ch23/` | 23장 위원회 안건·의사록과 기록 해시 사슬 | ch23_chain.py, ch23_limits.py |
| `ch24/` | 24장 최선집행·모형 변경 이력 | ch24_tcost.py, ch24_vectors.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(표준 라이브러리만 사용). 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
python -B ch01/ch01_replay.py
```

- 가상 자료를 쓰는 스크립트는 다른 자료 없이 돕니다.
- 사이트 자료를 읽는 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `src/`, `aifi_core/`, `site/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
