# Regression methods for demand / sales-quantity forecasting in fashion, apparel and footwear retail

Method note: all searches ran on 2026-10-15. Direct page fetches (WebFetch/curl) failed: DNS and proxy errors for arxiv.org, aisel.aisnet.org, run.unl.pt and repository.eafit.edu.co. So **every finding below comes from search-engine abstracts and snippets of the cited pages, not from a full-text read**. Numbers marked "(snippet)" should be checked against the full text before anyone quotes them in a final report. Cases are included only where the source itself names the algorithm.

## 1. Where were regression models used for fashion inventory and demand, and which algorithm was used in each?

### Takeaway
Regression has been documented across the whole fashion planning cycle:
- new-product demand prediction from attributes, using regression trees, Random Forest (RF), Support Vector Regression (SVR) and deep nets;
- markdown and price optimization, where a demand-response model feeds an optimizer (Rue La La, Zara, Zalando);
- in-season and seasonal sales forecasting with gradient boosting (XGBoost, LightGBM, CatBoost) at mid-sized retailers in Brazil, Turkey, Colombia and Iraq.

The most common pattern is tree ensembles (RF or gradient boosting) on product attributes plus price and promotion features. Deep and multimodal models are the main academic frontier (VISUELLE).

### Cited Findings

**Landmark / large-firm cases**
- **Rue La La (USA, online flash-sale retailer of designer apparel/accessories; LARGE/mid-large e-commerce). Peer-reviewed: Ferreira, Lee & Simchi-Levi, *Manufacturing & Service Operations Management*, 2016.**
  - Target: demand for styles never sold before, in limited-time flash-sale events.
  - Algorithm: **bagged regression trees**. Each style's demand is predicted from its own price, the average price of the other styles in the event, and other features. The authors chose the model for being "nonparametric" yet interpretable.
  - Optimization: tree predictions feed a multiproduct price-optimization algorithm with reference-price effects, built into a daily decision tool. — [Harvard DASH full text](https://dash.harvard.edu/bitstream/1/26964422/1/ferreira,lee,simchi-levi_analytics-for-an-online-retailer.pdf); [MIT DSpace](https://dspace.mit.edu/handle/1721.1/101783)
- **Rue La La results.**
  - A field experiment found that tool-recommended price increases for medium and high price-point products did not reduce sales — [Harvard DASH](https://dash.harvard.edu/handle/1/26964422).
  - A secondary Harvard D3 summary states revenue rose by "almost 10%". I could not confirm this figure in the abstract, so it should be treated as secondary — [Harvard D3](https://d3.harvard.edu/?p=2565); see also [INFORMS success story](https://www.informs.org/Impact/O.R.-Analytics-Success-Stories/The-Fashionable-Side-of-Analytics).
- **Zara / Inditex (Spain; LARGE). Peer-reviewed: Caro & Gallien, "Clearance Pricing Optimization for a Fast-Fashion Retailer", *Operations Research* 60(6), 2012.**
  - Before 2007, Zara set markdowns through a manual, informal process. It was replaced by "a formal forecasting model feeding a price optimization model".
  - The MIT thesis on the same project describes "a sales forecasting model that estimates consumer's reactions to price discounts" plus a linear optimization model.
  - Caution: the search snippets did not name the estimation technique. Caro & Gallien is widely described as a regression-based demand model, but I could not verify the word "regression" from the sources retrieved. A writer should cite it as a "statistical demand-response forecasting model" unless the full text is checked. — [IDEAS/RePEc](https://ideas.repec.org/a/inm/oropre/v60y2012i6p1404-1422.html); [LBS](https://www.london.edu/faculty-and-research/academic-research/c/clearance-pricing-optimization-for-a-fast-fashion-retailer); [MIT DSpace thesis](https://dspace.mit.edu/handle/1721.1/59180)
- **Zalando (Germany/EU; LARGE online fashion). Industry papers on arXiv (Kunz et al. 2023; Streeck et al. 2024).**
  - Approach: "forecast-then-optimize" markdown pricing. A single global deep-learning (transformer-based) demand model covers the entire assortment and gives weekly article-level forecasts over a 26-week horizon.
  - The model is evaluated under several discount scenarios, so it acts as a price-demand response regressor.
  - Scale is reported as about 900K articles across 25 countries in a Zalando slide deck. — [arXiv 2305.14406](https://arxiv.org/pdf/2305.14406); [CO@Work 2024 Zalando slides](https://co-at-work.zib.de/slides/COatWork2024_Gouttes_Zalando.pdf)
  - A search summary said a Zalando-linked post describes a move from **Random Forest to deep learning** for discount optimization. I did not retrieve that post directly (an AWS blog link appeared) — [AWS ML blog (Zalando)](https://aws.amazon.com/blogs/machine-learning/how-zalando-optimized-large-scale-inference-and-streamlined-ml-operations-on-amazon-sagemaker).

**Academic case studies with real company data**
- **Loureiro, Miguéis & da Silva (Portugal; Portuguese fashion retail company, size not stated in snippets). Peer-reviewed: "Exploring the use of deep neural networks for sales forecasting in fashion retail", *Decision Support Systems*, 2018, DOI 10.1016/j.dss.2018.08.010.**
  - Target: sales of new individual products in future seasons.
  - Features: product physical characteristics plus domain-expert opinion.
  - Algorithms: a deep neural network compared against decision trees, **Random Forest**, **SVR**, shallow ANN and **linear regression**. — [DSS record](https://doi.org/10.1016/j.dss.2018.08.010); [datalearner index](https://datalearner.com:8443/academic/journal-papers/0167-9236/volumes-and-issues/276/paper-detail/4589)
- **Sousa, Loureiro & Miguéis (European fashion retailer). Peer-reviewed: *Expert Systems with Applications* 259 (2025) 125313, "Predicting demand for new products in fashion retailing using censored data".**
  - Method: two stages. Stage 1 corrects demand that was censored by stockouts, using Expectation-Maximization among other approaches. Stage 2 predicts demand with **Random Forest, Deep Neural Networks and SVR**.
  - The EM-based correction had the highest potential, followed by RF. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0957417424021808)
- **DemandForest, van Steenbergen & Mes (Netherlands; validated on 5 companies). Peer-reviewed: *Decision Support Systems* 2020, "Forecasting demand profiles of new products".**
  - Method: K-means + **Random Forest + Quantile Regression Forest** to predict total new-product sales and demand profile. Numeric results were not seen. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0167923620301561)
- **VISUELLE benchmark, Nunalie (Italy; Italian fast-fashion company, 100 shops — mid-sized). Peer-reviewed / arXiv: Skenderi, Joppi, Denitto & Cristani, "Well Googled is Half Done" (GTM-Transformer).**
  - Data: 5,577 real new products sold 2016–2019. Each product has images, textual metadata (category, color, fabric), weekly sales and three Google Trends series.
  - Target: a 12-week sales curve for new products. The test set is the 497 most recent products, from SS/AW 2019.
  - Algorithm: a multimodal transformer encoder–decoder regressor (Google Trends encoder plus image and text features). — [arXiv 2109.09824](https://arxiv.org/abs/2109.09824); [GitHub HumaticsLAB/GTM-Transformer](https://github.com/HumaticsLAB/GTM-Transformer); [POP paper](https://arxiv.org/pdf/2207.11001)
  - The MDiFF paper describes VISUELLE as covering 667K users, 5,577 products and 100 Nunalie shops — [MDiFF arXiv 2412.06840](https://arxiv.org/pdf/2412.06840).
  - Other studies benchmarked XGBoost, MLP and LSTM on VISUELLE — [position paper arXiv 2211.04798](https://arxiv.org/pdf/2211.04798).
- **Turkish women's clothing retailer (Turkey; size not stated). Peer-reviewed: Kizgin, Alp, Aydin & Yu, *Science Progress* (SAGE) 2025.**
  - Target: sales by product group (bottoms, tops, one-piece, accessories, outerwear, shoes) during COVID-19 crisis conditions.
  - Algorithms: seven ML regressors, including CART, **gradient boosting, CatBoost, LightGBM, XGBoost** and MLP.
  - Findings: GB and CatBoost were best in groups with large sales shifts. MLP was best in low-volume groups (accessories, footwear). MLP, LightGBM and XGBoost were best in medium-volume groups (outerwear, underwear). — [PMC11752178](https://pmc.ncbi.nlm.nih.gov/articles/PMC11752178/); [SAGE](https://journals.sagepub.com/doi/full/10.1177/00368504241307719)
- **International fashion retailer in Iraq (64 weekly product-group series). Peer-reviewed: MDPI *Forecasting* 8(4):56, "Forecasting Intermittent Sales in Fashion Retail: A Two-Stage Machine Learning Approach".**
  - Method: one-stage vs. two-stage (occurrence + magnitude) models using **LightGBM, Random Forest and Gradient Boosting**, with quantile loss also used. — [MDPI](https://www.mdpi.com/2571-9394/8/4/56)

**SME / mid-sized and Latin American cases**
- **Medium-sized Brazilian clothing company. Peer-reviewed regional AIS journal: Lourenço, Januário & Santos, "Optimizing Sales Forecasting in Fashion: A Comparative Analysis of Machine Learning and Traditional Methods", *RELCASI* (Revista Latinoamericana y del Caribe de la AIS) Vol. 17, Iss. 1, Paper 6 (listed as 2025).**
  - Algorithm: **XGBoost** vs. a moving-average baseline, for sales of short-lived fashion products at an SME. — [AIS eLibrary](https://aisel.aisnet.org/relcasi/vol17/iss1/6/); [ResearchGate](https://www.researchgate.net/publication/398877986_Optimizing_Sales_Forecasting_in_Fashion_A_Comparative_Analysis_of_Machine_Learning_and_Traditional_Methods)
  - Venue caveat: the brief cites this as "AMCIS 2024". The sources I found list it in RELCASI, not in the AMCIS proceedings. It may have been presented at AMCIS and then published in RELCASI, but I could not confirm that.
- **"Kilt" clothing store (Italy, per the assignment; Rome not confirmed in snippets; single store = small business). Master's thesis: Tommaso Guasti, Nova SBE, 11 June 2024, "Data-Driven Inventory Management in Fashion Retail: A Machine Learning Approach to Demand Forecasting".**
  - Data: historical sales 2009–2023.
  - Goal: forecast annual product sales to prevent overstock.
  - Method: several **regression models** were compared, and **Random Forest** was the most effective. — [Nova SBE RUN repository PDF](https://run.unl.pt/bitstreams/d533db53-0c3c-48a6-aa7d-75aafc8d1708/download)
- **Colombian textile/apparel company with 187 stores (Colombia; mid/large). Thesis, EAFIT University (data 2021–2025).**
  - Target: daily store sales.
  - Algorithms compared: **Prophet, XGBoost, Random Forest and regularized linear regression**. — [EAFIT repository](https://repository.eafit.edu.co/bitstreams/238c58f0-e38f-4808-8436-c00b2c36e074/download)
- **Brazilian fashion retailer. Peer-reviewed: Padilha, Pereira & Esparza Albarracin, *Revista de Gestão (REGE)* 32(4), Nov 2025.**
  - Algorithms: **SARIMA vs. NNAR** (neural network autoregression) for short-term sales before, during and after COVID-19. This case is borderline: the models are time-series regressors without explicit exogenous features. — [Emerald / DOI 10.1108/REGE-01-2025-0007](https://doi.org/10.1108/REGE-01-2025-0007)
- **Spain (Universidad Politécnica de Madrid master's thesis, TFM, Isabel Adarve Álvarez).**
  - Builds an ML regression model to predict sales potential / units sold, and reviews trees, RF and SVR.
  - The snippet does not make clear whether the data is fashion. I did not verify that it is a fashion retailer, so it should be included only after checking. — [UPM TFM PDF](https://oa.upm.es/71445/1/TFM_ISABEL_ADARVE_ALVAREZ.pdf)

**Older classic**
- **Mostard, Teunter & de Koster (Netherlands; apparel). *EJOR* 2011, "Forecasting demand for single-period products: A case study in the apparel industry".** This is a classic case on single-period demand and order sizing. The algorithm details were not seen in the snippets. — [ResearchGate](https://www.researchgate.net/publication/227362081_Forecasting_demand_for_single-period_products_A_case_study_in_the_apparel_industry)

### Inferences
- **Random Forest** is the most frequently reported "winner" or strong baseline in small-data or attribute-based settings: Loureiro 2018, Sousa 2025, Kilt thesis, DemandForest.
- **Gradient boosting** (XGBoost, LightGBM, CatBoost) dominates the 2023–2026 SME and emerging-market cases: Brazil, Turkey, Colombia and Iraq.
- **Deep or multimodal regressors** appear mainly at large firms (Zalando) or on benchmarks (VISUELLE).
- The price-optimization cases (Rue La La, Zara, Zalando) all share a two-step design: first a regression or forecast of demand as a function of price, then a separate optimizer. Relevant for SMEs: the regression step can be reused for markdown decisions.

### Gaps
- Full texts could not be fetched, so the exact feature lists are unverified for the Kilt thesis, the RELCASI Brazil paper and the EAFIT thesis.
- I could not verify that Caro & Gallien's demand model is explicitly called a "regression".
- No Stitch Fix or ASOS engineering post naming a regression algorithm for quantity or demand forecasting was found within the search budget.
- No Mexican fashion case was found.

## 2. What accuracy and business results were reported?

### Takeaway
Business-impact figures are rare and come mostly from the large-firm landmark cases:
- Zara: about +6% clearance revenue in a controlled field experiment.
- Rue La La: price increases did not reduce sales; about +10% revenue according to a secondary source.

Academic SME studies mostly report accuracy only (R², MAPE, WAPE, RMSE), and the numbers vary widely by product category. The Kilt thesis reports a projected (not realized) profit uplift.

### Cited Findings
- **Zara:** in a controlled field experiment in all Belgian and Irish stores during fall–winter 2008, the new process **increased clearance revenues by about 6%**. Zara then rolled it out worldwide — [IDEAS/RePEc abstract](https://ideas.repec.org/a/inm/oropre/v60y2012i6p1404-1422.html). The MIT thesis instead reports about a 6% increase in clearance-sales **profits**, so the sources disagree on whether the metric is revenue or profit — [MIT DSpace](https://dspace.mit.edu/handle/1721.1/59180).
- **Rue La La:** the field experiment showed that recommended price increases on medium and high price points did not reduce sales — [Harvard DASH](https://dash.harvard.edu/handle/1/26964422). The revenue gain of "almost 10%" is reported by HBS D3 (secondary) — [Harvard D3](https://d3.harvard.edu/?p=2565).
- **Loureiro et al. 2018:** the deep model performed well, but on part of the metrics it was **not significantly better than Random Forest** and other shallow techniques — [DSS](https://doi.org/10.1016/j.dss.2018.08.010).
- **VISUELLE / GTM-Transformer:** WAPE 55.2% and MAE 30.2 with text + image + Google Trends inputs, versus 59% WAPE for a cross-attention explainable RNN baseline. Adding Google Trends improved WAPE by 1.5% (snippet) — [arXiv 2211.04798 position paper](https://arxiv.org/pdf/2211.04798); [arXiv 2109.09824](https://arxiv.org/html/2109.09824v6). A later journal version reports different metrics (RMSE 10.95, MAE 8.54, MAPE 16.5%), apparently under a different setup. **Do not mix the two sets of figures.**
- **Turkish women's clothing retailer:** MAPE varies widely by category, e.g. LightGBM 0.11 on outerwear vs. 0.91 on bottom wear, and CatBoost 0.33 on one-piece items (snippet; full table not verified). No inventory or business outcome was reported — [PMC11752178](https://pmc.ncbi.nlm.nih.gov/articles/PMC11752178/).
- **Iraq fashion retailer (MDPI):**
  - One-stage LightGBM WRMSSE 0.336 vs. two-stage 0.342.
  - RF one-stage: R² 0.621, RMSE 13.039. RF two-stage: R² 0.588, RMSE 13.608.
  - Gradient boosting one-stage: R² 0.656, RMSE 12.422 (snippet). — [MDPI Forecasting 8(4):56](https://www.mdpi.com/2571-9394/8/4/56)
- **Brazilian mid-sized clothing company (RELCASI):** XGBoost reduced errors and adapted better to changing market conditions. The moving average did well under stable conditions. The authors recommend combining methods. The exact MAPE values were not available in the abstract — [AIS eLibrary](https://aisel.aisnet.org/relcasi/vol17/iss1/6/).
- **Kilt thesis (Nova SBE 2024):** RF was the best regression model. The model **forecasts 2024 profits of 2.2 million vs. 1.4 million in 2023**. This is a projection from the thesis, not a realized result, and the currency is presumably EUR but not confirmed — [Nova SBE RUN](https://run.unl.pt/bitstreams/d533db53-0c3c-48a6-aa7d-75aafc8d1708/download).
- **Colombian 187-store textile company (EAFIT):** Prophet had the best global R² (0.7121). XGBoost stood out in nonlinear scenarios and RF in robustness to noise — [EAFIT](https://repository.eafit.edu.co/bitstreams/238c58f0-e38f-4808-8436-c00b2c36e074/download).
- **Brazilian fashion retailer (REGE 2025):** NNAR slightly outperformed SARIMA (metrics: RMSE, SMAPE, TAPE). Errors were higher during discount periods — [DOI 10.1108/REGE-01-2025-0007](https://doi.org/10.1108/REGE-01-2025-0007).
- **New fashion items with online trend signals (Springer chapter):** RF R² ≈ 0.8079 with history only, and ≈ 0.8127 after adding web trend features — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-27538-7_11).

### Inferences
- Realized inventory outcomes (overstock reduction, fewer stockouts, lower markdown cost) are almost never quantified in the SME academic cases. Business impact is documented mainly for Zara and Rue La La.
- Accuracy for new-product fashion forecasting is modest: WAPE above 50% on VISUELLE. Claims of very high R² on aggregate sales should not be transferred to SKU-level, new-product settings.

### Gaps
- No verified MAPE or WAPE for the RELCASI XGBoost study or the Kilt thesis.
- No verified stockout, overstock or markdown percentages for any SME case.
- Vendor claims such as "20–50% lower MAPE" found in a vendor blog were unsourced and are excluded — [alicelabs (excluded as unsourced)](https://alicelabs.ai/en/insights/ai-demand-forecasting).

## 3. Are there SME or Spanish / Latin American examples?

### Takeaway
Yes. Documented SME and mid-sized cases exist:
- Brazil: a medium-sized clothing company using XGBoost (RELCASI), and a fashion retailer using SARIMA/NNAR (REGE).
- Colombia: a 187-store textile/apparel firm using Prophet, XGBoost, RF and regularized linear regression (EAFIT thesis).
- Italy: the single-store Kilt using RF (Nova SBE thesis), and Nunalie with 100 shops (VISUELLE).
- Spain: Zara is the landmark, but it is a large firm.

No Mexican or Peruvian fashion-specific regression case was found.

### Cited Findings
- **Brazil, medium-sized clothing company: XGBoost vs. moving average** (peer-reviewed, RELCASI) — [AIS eLibrary](https://aisel.aisnet.org/relcasi/vol17/iss1/6/)
- **Brazil, fashion retailer: SARIMA vs. NNAR** (peer-reviewed, REGE 2025) — [DOI](https://doi.org/10.1108/REGE-01-2025-0007)
- **Colombia, textile/apparel company with 187 stores: Prophet / XGBoost / RF / regularized linear regression** (thesis, EAFIT) — [EAFIT](https://repository.eafit.edu.co/bitstreams/238c58f0-e38f-4808-8436-c00b2c36e074/download)
- **Spain, Zara (LARGE): demand-response forecasting plus price optimization**, with +6% clearance revenue (peer-reviewed, Operations Research 2012) — [IDEAS](https://ideas.repec.org/a/inm/oropre/v60y2012i6p1404-1422.html)
- **Italy, Kilt (small store): Random Forest** (thesis, Nova SBE 2024) — [RUN](https://run.unl.pt/bitstreams/d533db53-0c3c-48a6-aa7d-75aafc8d1708/download)
- **Italy, Nunalie (about 100 shops, fast fashion): VISUELLE multimodal regression benchmark** (peer-reviewed / arXiv) — [arXiv](https://arxiv.org/abs/2109.09824)
- **Portugal, fashion retailer: DNN vs. RF / SVR / linear regression** (peer-reviewed, DSS 2018) — [DSS](https://doi.org/10.1016/j.dss.2018.08.010)
- **Non-fashion LatAm references** (useful only as method context, not cases):
  - A Peruvian UPeU thesis on POS data with Prophet / XGBoost / decision tree — [UPeU](https://repositorio.upeu.edu.pe/bitstreams/8459d6a9-7928-42a3-ad59-c46edb87f371/download)
  - A Brazilian ENIAC paper comparing gradient boosting variants on retail and cosmetics data — [SBC ENIAC](https://sol.sbc.org.br/index.php/eniac/article/view/25731)

### Inferences
- LatAm evidence is recent (2024–2026) and concentrated in Brazil and Colombia. It favors gradient boosting and Prophet over classic linear regression.
- These studies report accuracy rather than inventory KPIs. There is room for an applied SME study that links forecasts to order quantities and markdowns.

### Gaps
- No Mexican, Peruvian, Chilean or Argentine fashion/footwear regression case was found within the search budget. Repositories worth a targeted search: UNAM, Tec de Monterrey, PUCP, Universidad de Chile, and TESEO (Spain).
- No Spanish SME fashion case (other than Zara) with a stated algorithm was found.
- The Colombian company in the EAFIT thesis is unnamed in the snippets.
