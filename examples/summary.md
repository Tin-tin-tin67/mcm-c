| Problem Chosen | MCM Practice · Summary Sheet | Team Control Number |
|:--------------:|:----------------------------:|:-------------------:|
| C | Wimbledon · Point forecasting | Practice only |

# Recent Form and Serve Advantage in Point Forecasting

**Summary**

Before a point starts, the identity of the server is already known. We ask whether the outcomes of earlier points add predictive value after accounting for this advantage. Our sample contains 7,284 points in 31 matches from the featured Wimbledon data supplied with the 2024 MCM Problem C.

**Design.** We sorted match IDs and kept each match intact. We estimated the server's win probability on 18 matches, chose the smoothing rate on six and evaluated once on the remaining seven. This split tests transfer to other matches in this draw. Players may recur across rounds.

**Model.** Let $b_t$ denote the serve-only probability that player one wins point $t$. Starting with $s_1=0$ for each match, we predict before observing the outcome $y_t$ and then update the state.

$$
p_t=\min(1,\max(0,b_t+0.2s_t)), \qquad
s_{t+1}=(1-\alpha)s_t+\alpha(y_t-b_t).
$$

**Evidence.** The selected rate was 0.05. We averaged squared probability errors within each match and weighted matches equally. Lower scores indicate better forecasts.

| Forecast | Validation Brier | Test Brier |
|:---------|-----------------:|-----------:|
| Server only | 0.213107 | 0.224636 |
| Server and recent residuals | 0.211460 | 0.224108 |

**Decision.** The adjustment reduced error in four of seven matches. The mean change was −0.000528, with an exploratory 95% paired bootstrap interval of [−0.001542, 0.000368] from 5,000 match resamples. The interval spans zero. We would keep the serve-only rule for now and test the adjustment on another tournament before using it for coaching. Differences in player strength could also explain persistent residuals.

**Keywords** · sequential prediction, calibration, match-level resampling

*Training excerpt. Source: COMAP, 2024 MCM Problem C, Wimbledon featured matches. Reproduction: tennis.py, seed 2027.*
