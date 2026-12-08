<img src="assets/hero.png" alt="Profile banner: Hubert Cendana, HUB37T. AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN. A single cobalt line turns like a trace on a technical diagram." width="100%">

## Hubert Cendana · `HUB37T`

I'm a Computer Science undergraduate interested in how networks and AI work together. I have hands-on experience with network deployment, system configuration, 5G infrastructure, and Edge AI through AI-RAN. My projects include an MLOps pipeline for rain prediction in Malang and computer vision applications for waste detection and vehicle tracking. I'm especially curious about what it takes to run AI reliably at the network edge.

&nbsp;

## Selected projects

### [MLOps Rain Prediction](https://github.com/HUB37T/MLOps-Rain-Prediction)

An experimental system that estimates the chance of rain over the next three hours in the city of Malang (not an official weather warning). Hourly weather data is pulled from Open-Meteo and saved with timestamps, then validated, with failing data set aside in a quarantine folder. The cleaned data trains a model whose versions are tracked in the MLflow Model Registry. Datasets are versioned with DVC, and a GitHub Actions workflow reruns training and metric validation before a candidate model is registered. A FastAPI backend serves the predictions to a React dashboard, all orchestrated with Docker Compose.

![MLOps Rain Prediction pipeline: Open-Meteo, ingestion, validation, training with MLflow and DVC, FastAPI, React dashboard. A GitHub Actions workflow reruns training and registers candidate models as Staging.](assets/project-rain.svg)

Stack: Python, scikit-learn, MLflow, DVC, FastAPI, React, TypeScript, Vite, Docker Compose, GitHub Actions.

&nbsp;

### [WasteNot AI](https://github.com/waste-not-app/waste-not-ai)

The AI component of the WasteNot platform, in the `waste-not-app` organization's repository. YOLO detects candidate objects in a photo, and the user confirms which one it is. The system then gives a single handling recommendation (Reduce, Reuse, Recycle, or Trash) based on reviewed guides. Gemini helps compose the structured result, which is checked again against the evidence in those guides.

![WasteNot AI pipeline: photo, YOLO11 detection, user confirmation, guides and Gemini, one handling method.](assets/project-wastenot.svg)

My contribution to this repo: 25 commits, mostly YOLO tuning experiments, dataset audits, and preparing the model bundle.

Stack: Python, FastAPI, YOLO11 (Ultralytics), Gemini, Docker.

&nbsp;

### [TRAQ / Vehicle Tracking](https://github.com/HUB37T/Vehicle-Tracking)

An app that analyzes fixed-camera footage: it counts cars, motorcycles, buses, and trucks crossing a virtual line in both directions, and shows a congestion indication for a selected area. YOLO detects the vehicles, ByteTrack keeps each vehicle's ID across frames, and Streamlit provides the interface. It was built as the final project for a Digital Image Processing and Computer Vision course.

![TRAQ pipeline: fixed-camera video, YOLO detection, ByteTrack tracking, two-way counting line, congestion indicator, Streamlit interface.](assets/project-traq.svg)

Stack: Python, YOLO, ByteTrack, Streamlit.

&nbsp;

## Areas of focus

![Five areas: AI/ML, Computer Vision, Network Infrastructure, 5G, and AI-RAN. AI/ML and Computer Vision appear in the projects above; the other three are hands-on experience outside them.](assets/focus.svg)

&nbsp;

## Activity

The graphics below are rebuilt automatically every day by GitHub Actions from this account's data.

![GitHub contribution graph for the last 12 months, with current streak, longest streak, and active days.](assets/activity.svg)

![Number of public repos by primary language.](assets/languages.svg)

![The five most recently updated public repos.](assets/recent-repos.svg)
