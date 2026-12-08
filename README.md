<img src="assets/profile.svg" alt="Profile sheet for Hubert Cendana (HUB37T): AI/ML, Computer Vision, Network Infrastructure, 5G, AI-RAN. It shows the pipelines of three projects (MLOps Rain Prediction, WasteNot AI, TRAQ), five areas of focus, GitHub activity for the last 12 months, a toolbox, and an open question about running AI reliably at the network edge." width="100%">

<p align="center">
  <a href="https://github.com/HUB37T/MLOps-Rain-Prediction">MLOps Rain Prediction</a> ·
  <a href="https://github.com/waste-not-app/waste-not-ai">WasteNot AI</a> ·
  <a href="https://github.com/HUB37T/Vehicle-Tracking">TRAQ</a>
</p>

I'm a Computer Science undergraduate interested in how networks and AI work together. I have hands-on experience with network deployment, system configuration, 5G infrastructure, and Edge AI through AI-RAN. My projects include an MLOps pipeline for rain prediction in Malang and computer vision applications for waste detection and vehicle tracking. I'm especially curious about what it takes to run AI reliably at the network edge.

<details>
<summary><b>Project details</b></summary>

### [MLOps Rain Prediction](https://github.com/HUB37T/MLOps-Rain-Prediction)

An experimental system that estimates the chance of rain over the next three hours in the city of Malang (not an official weather warning). Hourly weather data is pulled from Open-Meteo and saved with timestamps, then validated, with failing data set aside in a quarantine folder. The cleaned data trains a model whose versions are tracked in the MLflow Model Registry. Datasets are versioned with DVC, and a GitHub Actions workflow reruns training and metric validation before a candidate model is registered. A FastAPI backend serves the predictions to a React dashboard, all orchestrated with Docker Compose.

Stack: Python, scikit-learn, MLflow, DVC, FastAPI, React, TypeScript, Vite, Docker Compose, GitHub Actions.

### [WasteNot AI](https://github.com/waste-not-app/waste-not-ai)

The AI component of the WasteNot platform, in the `waste-not-app` organization's repository. YOLO detects candidate objects in a photo, and the user confirms which one it is. The system then gives a single handling recommendation (Reduce, Reuse, Recycle, or Trash) based on reviewed guides. Gemini helps compose the structured result, which is checked again against the evidence in those guides.

My contribution to this repo: 25 commits, mostly YOLO tuning experiments, dataset audits, and preparing the model bundle.

Stack: Python, FastAPI, YOLO11 (Ultralytics), Gemini, Docker.

### [TRAQ / Vehicle Tracking](https://github.com/HUB37T/Vehicle-Tracking)

An app that analyzes fixed-camera footage: it counts cars, motorcycles, buses, and trucks crossing a virtual line in both directions, and shows a congestion indication for a selected area. YOLO detects the vehicles, ByteTrack keeps each vehicle's ID across frames, and Streamlit provides the interface. It was built as the final project for a Digital Image Processing and Computer Vision course.

Stack: Python, YOLO, ByteTrack, Streamlit.

</details>
