---
layout: page
title: Marketing Experimentation & Pricing Analytics
description: DBSCAN geo-split design, Bayesian (PyMC) geo-experiments ($1M incremental annual revenue), and demand elasticity modeling.
img: assets/img/work_experimentation_pricing.png
importance: 2
category: work
---

<div class="row">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.html path="assets/img/work_experimentation_pricing.png" title="Marketing Experimentation and Pricing Analytics" class="img-fluid rounded z-depth-1" %}
    </div>
</div>
<div class="caption">
    Geo-experimentation workflow combining spatial clustering, Bayesian causal inference, and pricing elasticity analysis.
</div>

### Overview

Measuring marketing incrementality and pricing sensitivity in real-world commerce requires causal methods that remain reliable when user-level randomization is impractical or noisy. I built reusable experimentation tooling and Bayesian causal models to turn media spend and pricing tests into clear revenue decisions.

### Key Initiatives & Measurable Impact

- **DBSCAN Clustering Tool for Unbiased Geo-Splits:** Developed a spatial clustering workflow using **DBSCAN** to group geographic markets and construct balanced, low-spillover control and treatment splits for regional A/B experiments.
- **Bayesian Geo-Experiment Analysis ($1M Incremental Annual Revenue):** Implemented hierarchical Bayesian inference models in **PyMC** to quantify incremental lift and posterior uncertainty across marketing geo-experiments, driving **$1M in incremental annual revenue**.
- **Pricing Elasticity & Automated Pricing Foundations:** Designed and analyzed controlled pricing experiments to estimate product-level demand elasticity, establishing the analytical foundation for automated pricing workflows.

### Methods & Technical Stack

- **Modeling:** DBSCAN spatial clustering, Bayesian structural & hierarchical modeling (PyMC), causal inference, price elasticity estimation
- **Experimentation:** Geo-split A/B test design, power analysis, posterior lift estimation
- **Stack:** Python, PyMC, SQL, Snowflake, Airflow, Tableau, Looker

**Tags:** A/B Testing, Bayesian Inference, Causal Inference, Geo-Experiments, Pricing
