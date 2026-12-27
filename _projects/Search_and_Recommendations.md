---
layout: page
title: Search & Recommendations at Scale
description: Two-tower deep learning retrieval, logged-out recommendations ($3M annual revenue), and impression-aware search ranking (+3% CTR).
img: assets/img/work_search_recs.png
importance: 1
category: work
---

<div class="row">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.html path="assets/img/work_search_recs.png" title="Search and Recommendations Architecture" class="img-fluid rounded z-depth-1" %}
    </div>
</div>
<div class="caption">
    High-level overview of real-time retrieval, logged-out recommendations, and impression-aware search ranking.
</div>

### Overview

At e-commerce scale, helping both returning customers and first-time visitors discover the right products quickly is one of the highest-leverage applications of machine learning. Across search and recommendation surfaces, I designed and shipped production ML systems that balance relevance, latency, and cold-start coverage for **5M+ users**.

### Key Initiatives & Measurable Impact

- **Logged-Out User Recommendation Model ($3M Annual Revenue):** Built a cold-start recommendation model tailored to anonymous and logged-out shoppers using session context and item co-interaction signals, unlocking **$3M in incremental annual revenue**.
- **Two-Tower Deep Learning Retrieval (5M+ Users):** Designed and deployed a two-tower neural retrieval architecture separating user/context and catalog item encoders, enabling low-latency real-time personalized recommendations across **5M+ users**.
- **Impression-Aware Search Ranking (+3% CTR):** Incorporated historical user impression signals into search ranking features and scoring models to reduce repetitive exposure and surface higher-relevance items, improving search **click-through rate (CTR) by +3%**.

### Methods & Technical Stack

- **Modeling:** Two-tower neural retrieval, collaborative & session-based recommendations, learning-to-rank feature engineering
- **Evaluation:** Offline ranking metrics paired with online A/B experimentation
- **Stack:** Python, PyTorch, TensorFlow, SQL, Snowflake, GCP, Docker

**Tags:** Recommendation Systems, Search Ranking, Deep Learning, Production ML
