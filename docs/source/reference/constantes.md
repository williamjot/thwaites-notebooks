# Constantes físicas e convenções

Todas as constantes compartilhadas ficam centralizadas em `thwaites_dyn.constantes`:

| Constante | Símbolo | Valor | Unidade |
|---|---|---|---|
| Densidade do gelo (`RHO_I`) | $\rho_i$ | $917$ | $\mathrm{kg\,m^{-3}}$ |
| Densidade da água do mar (`RHO_W`) | $\rho_w$ | $1028$ | $\mathrm{kg\,m^{-3}}$ |
| Fator hidrostático (`K`) | $K = \rho_w / (\rho_w - \rho_i)$ | $9{,}261$ | adimensional |
| Época de referência (`T0`) | $T_0$ | $2022{,}0$ | ano decimal |
| Equivalência de nível do mar | — | $362$ | $\mathrm{Gt\,mm^{-1}}$ |

## Convenções espaciais e de sinais

- **Projeção cartográfica:** Estereográfica Polar Sul (**EPSG:3031**, latitude de verdadeira escala $71^\circ\text{S}$).
- **Tempo:** ano juliano decimal ($t = 2018 + \text{delta\_time} / (365{,}25 \times 86\,400)$ para o ICESat-2).
- **Sinais:** taxas de elevação ($\mathrm{d}h/\mathrm{d}t$) e de massa ($\dot M$) são **negativas** quando há perda de gelo; distância à linha de aterramento ($d_{GL}$) é **positiva** para o interior sobre gelo aterrado.
- **Unidades independentes de incerteza:** trilhas inteiras (RGT) na validação cruzada de $\mathrm{d}h/\mathrm{d}t$ (1 km), blocos de 40 km nos mapas GLAS (2 km), blocos de 25 km $\times$ campanhas no bootstrap em dois níveis dos efeitos fixos e graus de liberdade efetivos AR(1) nas séries mensais do GRACE-FO.
