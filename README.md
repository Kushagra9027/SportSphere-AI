# 🏏 Sportsphere-AI

> **AI-powered Cricket Analytics & IPL Match Prediction Platform** built using **React, FastAPI, Python, and Machine Learning**.

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-red?style=for-the-badge)

---

# 📌 Overview

Sportsphere-AI is a full-stack cricket analytics and IPL match prediction platform that leverages Machine Learning and historical IPL data to provide meaningful insights into matches, teams, players, and venues.

The application combines a modern React frontend with a FastAPI backend, allowing users to analyze cricket statistics through an intuitive interface while predicting IPL match outcomes using a trained Random Forest model.

Whether you're a cricket enthusiast, analyst, or developer, Sportsphere-AI offers powerful analytics and intelligent predictions in one platform.

---

# ✨ Features

- 🏏 IPL Match Winner Prediction
- 📊 Team Performance Analytics
- 👤 Player vs Team Analysis
- ⚔️ Player vs Player Comparison
- 🏟️ Venue Statistics
- 🎯 Toss Impact Analysis
- 📈 Team Strength Calculation
- 🤖 Machine Learning Prediction Model
- ⚡ FastAPI REST APIs
- 💻 Interactive React Frontend
- 📉 Historical IPL Data Analysis
- 📋 Detailed Match Insights

---

# 🛠 Tech Stack

## Frontend

- React.js
- JavaScript
- HTML5
- CSS3

## Backend

- FastAPI
- Python

## Machine Learning

- Scikit-learn
- Random Forest Classifier
- Pandas
- NumPy

## Visualization

- Matplotlib
- Seaborn

## Development Tools

- Git
- GitHub
- VS Code

---

# 📂 Project Structure

```text
Sportsphere-AI/
│
├── backend/
│   ├── api/
│   ├── models/
│   ├── services/
│   ├── utils/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
│
├── datasets/
│
├── models/
│
├── notebooks/
│
├── screenshots/
│
├── README.md
│
└── .gitignore
```

---

# 📊 Dataset

The project is built using historical IPL datasets containing detailed match and ball-by-ball information.

The dataset includes:

- Match Details
- Teams
- Players
- Venues
- Toss Information
- Match Results
- Batting Statistics
- Bowling Statistics
- Seasons
- Ball-by-ball Events

These datasets are cleaned, transformed, and engineered into meaningful features for analytics and prediction.

---

# 🤖 Machine Learning Model

The match prediction engine is trained on historical IPL matches.

### Model Used

- Random Forest Classifier

### Feature Engineering

The prediction model uses features such as:

- Batting Team
- Bowling Team
- Venue
- Toss Winner
- Toss Decision
- Season
- Team Strength
- Recent Team Form
- Head-to-Head Performance
- Venue Strength

The model analyzes historical trends to estimate the winning probability for upcoming matches.

---

# 📡 API Features

The FastAPI backend provides RESTful APIs for:

- Match Winner Prediction
- Player vs Team Statistics
- Player vs Player Analysis
- Team Statistics
- Venue Analytics
- Toss Analysis
- Team Strength Metrics
- Historical Match Insights

---

# 🚀 Installation

## Clone the Repository

```bash
git clone https://github.com/Kushagra9027/Sportsphere-AI.git

cd Sportsphere-AI
```

---

## Backend Setup

```bash
cd backend

pip install -r requirements.txt

uvicorn main:app --reload
```

Backend will start at:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

## Frontend Setup

```bash
cd frontend

npm install

npm start
```

Frontend will run at:

```
http://localhost:3000
```

---

# 💻 Usage

1. Start the FastAPI backend.
2. Start the React frontend.
3. Open the application in your browser.
4. Navigate to the Prediction page.
5. Select teams and match details.
6. View predicted match winner.
7. Explore player, venue, and team analytics.

---

# 📈 Future Improvements

- 🔴 Live IPL Match Prediction
- 📊 Interactive Analytics Dashboard
- 👤 User Authentication
- ☁️ Cloud Deployment
- 📱 Mobile Responsive UI Enhancements
- 🤖 Deep Learning Models
- 🏆 Fantasy Cricket Recommendation System
- 📡 Real-time Match Data Integration

---

# 📸 Screenshots

Create a folder named **screenshots** and add images like:

```
screenshots/

├── home.png

├── prediction.png

├── analytics.png

├── venue.png

└── player.png
```

Then display them:

```markdown
## Home

![Home](screenshots/home.png)

## Prediction

![Prediction](screenshots/prediction.png)

## Analytics

![Analytics](screenshots/analytics.png)
```

---

# 🤝 Contributing

Contributions are always welcome!

1. Fork the repository
2. Create a new branch

```bash
git checkout -b feature-name
```

3. Commit your changes

```bash
git commit -m "Add new feature"
```

4. Push your branch

```bash
git push origin feature-name
```

5. Open a Pull Request

---

# 📄 License

This project is licensed under the **MIT License**.

---

# 👨‍💻 Author

**Kushagra Pandey**

🎓 B.Tech CSE Student

💻 AI | Machine Learning | Data Analytics | Full Stack Development

### GitHub

https://github.com/Kushagra9027

### LinkedIn

https://www.linkedin.com/in/kushagra-pandey/

---

## ⭐ Support

If you found this project useful, please consider giving it a **⭐ Star** on GitHub.

It motivates me to build more open-source projects and continuously improve this platform.

---

## 🙌 Acknowledgements

- IPL Historical Dataset
- Scikit-learn
- FastAPI
- React
- Pandas
- NumPy
- Matplotlib
- Open Source Community

---

> **Sportsphere-AI — Transforming Cricket Analytics with Data and Artificial Intelligence. 🏏🤖**