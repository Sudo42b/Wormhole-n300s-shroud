# Wormhole n300s P12 팬 어댑터

Tenstorrent Wormhole n300s의 Active Cooling Kit(TX-01001)에서 블로워와 철판을 떼고, 그 자리에 120mm 팬(ARCTIC P12 Pro LN)을 다는 3D 프린트 부품입니다. 카드에 붙어 있는 플라스틱 덕트는 그대로 둡니다.

![어댑터](docs/adapter.png)

> **초안입니다. 아직 출력하거나 카드에 끼워 본 적이 없습니다.** 치수는 사진에서 추정했습니다. 출력 전에 아래 "실측할 값"을 확인하세요.

> **냉각 주의.** n300s는 30 CFM 이상이 필요하고 TBP는 300W입니다. 이 어댑터에 P12 Pro LN을 달면 약 18 CFM이 한계로 추정됩니다(실측 아님). 300W 부하를 계속 거는 용도로는 권하지 않습니다. 냉각이 부족하면 성능이 떨어지고 카드가 손상될 수 있습니다. 정품 블로워는 보관하세요.

## 파일

| 경로 | 내용 |
|---|---|
| `src/adapter.py` | 현재 설계. 치수를 바꾸는 곳 |
| `out/p12_adapter_DRAFT.stl` | 슬라이서용 |
| `out/p12_adapter_DRAFT.step` | 다른 CAD에서 편집용 |
| `src/shroud.py` | 덕트까지 떼고 카드에 직접 다는 이전 안. 사용하지 않음 |

## 실측할 값

| 잴 곳 | 모델 값 | `src/adapter.py` | 근거 |
|---|---|---|---|
| 철판 왼쪽 구멍 중심 ↔ 오른쪽 구멍 중심 | 89.7mm | `HOLE_3 - HOLE_1` | 사진. 전체 크기가 2~3% 다를 수 있음 |
| 블로워 출구 바깥 폭 | 60mm | `NOSE_W` | 사진 |
| 블로워 출구 바깥 높이 | 31mm | `NOSE_H` | 임의 값 |
| 덕트에 들어가는 깊이 | 12mm | `NOSE_L` | 임의 값 |
| 철판이 꺾인 부분의 높이 차이 | 반영 안 함 | 없음 | 사진으로 알 수 없음 |

## 빌드

[text-to-cad](https://github.com/earthtojake/text-to-cad)의 `cad` 0.11.31을 씁니다. 첫 실행 때 CAD 커널(약 240MB)을 받습니다.

```bash
uv tool install cad==0.11.31
cad server start
cad run src/adapter.py        # 모델 id를 출력합니다
cad model export <id> out/p12_adapter_DRAFT.stl --tolerance 0.05
cad model export <id> out/p12_adapter_DRAFT.step
```

## 출력과 조립

1. PETG 또는 ASA로, 120×120mm 팬 면을 베드에 놓고 출력합니다. 크기는 120×120×116mm입니다.
2. PC 전원을 끄고 블로워와 철판을 뗍니다. 철판을 덕트에 고정하던 태핑 나사 3개는 다시 씁니다.
3. 어댑터의 사각 끝을 덕트에 넣고 나사 3개로 고정합니다.
4. 팬을 바람이 덕트 쪽으로 불게 달고, 메인보드 팬 헤더에 연결해 100%로 고정합니다. 팬 무게로 처지지 않게 받쳐 주세요.
5. 낮은 부하부터 올리면서 `tt-smi`로 온도를 확인합니다.

## 출처

- [Tenstorrent Wormhole 사양](https://docs.tenstorrent.com/aibs/wormhole/index.html), [Active Cooling Kit 설치](https://docs.tenstorrent.com/aibs/wormhole/ack.html)
- [ARCTIC P12 Pro LN 사양서](https://www.arctic.de/media/92/ca/e0/1771239441/Spec_Sheet_P12_Pro_LN_EN.pdf)

Tenstorrent, ARCTIC과 관계없는 개인 프로젝트입니다.
