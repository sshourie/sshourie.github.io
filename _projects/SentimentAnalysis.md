---
layout: page
title: Web Scraping and Sentiment Analysis 
description: Using Selenium for web scraping and then using Transformers for sentiment analysis.
img: assets/img/SentimentAnalysis1.png
importance: 6
category: work
giscus_comments: false
---

<div class="row">
    <div class="col-sm mt-3 mt-md-0">
        {% include figure.html path="assets/img/sentiment_analysis2.jpg" title="Sentiment Analysis" class="img-fluid rounded z-depth-1" %}
    </div>
</div>
<div class="caption">
    Sentiment Analysis on textual data scraped from an advertisement survey website
</div>

This project involved using Selenium to automate data downloading (web scraping) for a large set of advertisements. After that, I used pre-trained transformers from HuggingFace to perform sentiment analysis on textual responses.

This was a great project as I had never worked on web scraping before; using Selenium automates a lot of manual work, though you always need to weigh the tradeoff of writing and debugging automation code versus a manual download process that might take under an hour.

After scraping the data from the website, I performed sentiment analysis to classify the textual responses to each advertisement as "Positive", "Negative", or "Neutral". I tried a few different models, including GPT-3.5 via the OpenAI API, and ultimately chose a pre-trained transformer from [HuggingFace](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest) (a RoBERTa model pre-trained for sentiment analysis) because it is free to use, accurate, and scalable for large volumes of text inputs.

See the code on GitHub [here](https://github.com/sshourie/ads-sentiment/tree/main); note that the script requires login credentials for iSpot.tv, from where the advertisement data is scraped.

**Tags:** Python, Selenium, NLP