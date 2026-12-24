# Run F1: 8 small roles that read only the shared sheet, manager haiku, final look always
- making: 13 calls, $0.0200 (manager 23%), 2.9 min, $0.060 per minute of video
- faults found by code: first join 4, final 0; manager's last look: {"ok": true, "role": "", "change": ""}
- fix 1 (pot 1.25x as wide): $0.0015, 61 s, looked: pot, applied: True, faults 0 -> 0
- fix 2 (pot 1.4x as big in p1-p3): $0.0094, 186 s, looked: pot, pot, pic1, pot, grew [1.0, 1.0, 1.0], faults after the owner 1 -> 0
- faults of the first join:
  - SMALL headline: "Forget to water?" is only 13 high
  - OVERLAP pic2+product: product (x 378..702 y 454..778) lies on pic2 (x 366..392 y 510..538)
  - OVERLAP price+product: product (x 116..405 y 503..792) lies on price (x 341..619 y 620..780)
  - OVERLAP pic2+price: pic2 (x 250..350 y 240..680) lies on price (x 341..619 y 620..780)
