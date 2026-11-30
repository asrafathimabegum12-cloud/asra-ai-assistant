# Asra's AI Assistant – Complete Project Documentation

## 1. Project Overview

**Asra's AI Assistant** is a full-stack, AI-powered career guidance and learning platform developed to help students and job seekers improve their technical knowledge, prepare for job opportunities, and achieve their career goals.

The platform brings multiple career development tools together, including an AI Tutor, Practice Tests, Resume Analyzer, ATS Analysis, Job Recommendations, Performance Tracking, Learning Plans, and Mock Interview Preparation.

It uses Artificial Intelligence to provide interactive learning assistance and career-related support while maintaining user information and learning activities through a backend database.

**Live Application:** https://asra-ai-assistant.onrender.com/

**GitHub Repository:** https://github.com/asrafathimabegum12-cloud/asra-ai-assistant

---

## 2. Project Objectives

The main objectives of this project are:

1. To provide AI-powered personalized learning assistance.
2. To help students prepare for technical assessments and interviews.
3. To analyze resumes and identify areas for improvement.
4. To help users understand their ATS compatibility.
5. To provide job recommendations based on career interests.
6. To monitor learning progress and assessment performance.
7. To organize career goals and learning activities.
8. To provide an integrated platform for career development.

---

## 3. Features and Modules

### 3.1 User Onboarding and Profile Management

- Multi-step onboarding process.
- Collection of personal and educational information.
- Career interests and target job roles.
- Programming languages and technical skills.
- Career goals and preferred learning styles.
- Resume upload support.
- Profile information storage using MongoDB.

### 3.2 Personalized Dashboard

- Centralized access to application modules.
- Displays relevant user information.
- Provides navigation to learning and career tools.
- Shows an overview of career and learning activities.

### 3.3 AI Tutor

- Interactive AI-powered question-answering system.
- Explains technical and academic concepts.
- Supports programming-related questions.
- Provides learning assistance through conversational interaction.
- Supports PDF-based document learning.

**AI Integration:** Google Gemini API.

### 3.4 Practice Tests

Provides subject-based assessments to help users improve their technical and analytical skills.

Subjects include:

- Python
- SQL
- Data Science
- Aptitude

Features include question presentation, answer submission, evaluation, and score tracking.

### 3.5 Performance Tracker

- Tracks completed practice tests.
- Calculates average and best scores.
- Maintains previous attempts.
- Displays subject-wise performance.
- Helps users monitor their assessment progress.

### 3.6 AI Resume Analyzer

- Accepts resume file uploads.
- Processes resume information.
- Identifies relevant skills.
- Provides resume analysis and improvement suggestions.
- Helps users understand their professional profile.

### 3.7 ATS Resume Analyzer

The ATS module helps users evaluate their resumes against job requirements.

- Resume and job requirement comparison.
- Relevant skill identification.
- Keyword matching.
- Identification of missing skills.
- Suggestions for improving resume compatibility.

### 3.8 Job Recommendations and Application Tracker

- Displays career-related job recommendations.
- Helps users explore relevant job opportunities.
- Supports job application tracking.
- Organizes application-related information.

### 3.9 Personalized Learning Plans

- Provides structured learning plans.
- Helps users organize learning activities.
- Supports career-oriented skill development.
- Encourages continuous learning.

### 3.10 Mock Interview Preparation

- Supports interview practice for technical and Data Science-related roles.
- Provides different interview formats and difficulty levels.
- Evaluates submitted interview responses.
- Provides performance-related feedback.

### 3.11 Career Roadmap

- Helps users organize career goals.
- Supports skill development planning.
- Provides structured career preparation guidance.

### 3.12 Study Planner

- Helps organize study activities.
- Supports preparation schedules.
- Helps users maintain consistent learning routines.

### 3.13 Notes Management

- Allows users to create and manage learning notes.
- Helps organize important study information.
- Supports revision and knowledge management.

### 3.14 Achievements and Activities

- Tracks learning-related achievements.
- Encourages consistent learning.
- Provides an overview of completed activities.

### 3.15 Quiz and Question Bank

- Provides additional practice questions.
- Supports technical knowledge assessment.
- Helps users prepare for examinations and interviews.

---

## 4. Technologies and Tools Used

| Category | Technology |
|---|---|
| Frontend | HTML5 |
| Styling | CSS3 |
| Frontend Programming | JavaScript |
| Backend Language | Python |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Database | MongoDB |
| Database Driver | Motor |
| AI Integration | Google Gemini API |
| AI Model | Gemini 3 Flash Preview |
| Communication | REST APIs |
| Data Format | JSON |
| Development Environment | Visual Studio Code |
| Version Control | Git |
| Code Hosting | GitHub |
| Deployment Platform | Render |
| API Testing | FastAPI Swagger UI |

---

## 5. System Architecture

The application follows a frontend-backend architecture.

### Architecture Diagram

```text
             USER
               |
               v
      FRONTEND APPLICATION
        HTML / CSS / JS
               |
               v
        FASTAPI BACKEND
               |
       +-------+-------+
       |       |       |
       v       v       v
    MongoDB  Gemini   API
    Database   AI   Services
       |       |       |
       +-------+-------+
               |
               v
        RESPONSE TO USER
```

### 5.1 Frontend Layer

The frontend is developed using HTML, CSS, and JavaScript.

Responsibilities:

- Displaying application pages.
- Collecting user information.
- Sending requests to backend APIs.
- Displaying AI-generated responses.
- Presenting assessment results and progress information.

### 5.2 Backend Layer

The backend is developed using Python and FastAPI.

Responsibilities:

- Handling HTTP requests.
- Processing application logic.
- Managing user profile information.
- Communicating with MongoDB.
- Integrating AI services.
- Returning API responses.

### 5.3 Database Layer

MongoDB provides persistent storage for application information.

The backend uses Motor for asynchronous MongoDB operations.

### 5.4 AI Layer

Google Gemini API provides AI capabilities for conversational learning and other supported AI-powered application features.

---

## 6. Database Design

MongoDB is used as the primary database.

### User Profile Collection

Collection name: `user_profiles`

The logical user profile structure includes:

```text
user_profiles
│
├── user_id
├── personal_information
│   ├── full_name
│   ├── preferred_name
│   ├── email
│   ├── phone_number
│   ├── date_of_birth
│   ├── gender
│   ├── current_city
│   └── country
│
├── education
│   ├── highest_education_level
│   ├── degree_course
│   ├── specialization_branch
│   ├── college_university
│   └── graduation_year
│
├── career_information
├── skills
├── career_goals
├── resume_information
├── created_at
└── updated_at
```

Other application modules use their respective data structures for storing relevant information, such as assessment attempts, interview records, job applications, and learning activities.

---

## 7. API Development

FastAPI is used to develop RESTful APIs that connect the frontend with the backend.

The application provides API functionality for:

| Module | API Functionality |
|---|---|
| User Profiles | Profile creation and retrieval |
| AI Tutor | AI question answering and document upload |
| Practice Tests | Questions and assessment submission |
| Performance | Assessment history and results |
| Resume Analyzer | Resume upload and analysis |
| ATS Analyzer | Resume and job requirement analysis |
| Jobs | Job recommendations and applications |
| Learning | Learning plan management |
| Interviews | Interview practice and history |
| Planner | Study planning |
| Roadmap | Career planning |
| Notes | Notes management |
| Achievements | Achievement tracking |
| Quiz | Quiz-related activities |
| Question Bank | Technical question management |

### API Documentation

FastAPI automatically generates interactive API documentation using Swagger UI.

**Live API Documentation:**

https://asra-ai-assistant.onrender.com/docs

**Local API Documentation:**

http://127.0.0.1:8018/docs

---

## 8. Installation and Execution

### Prerequisites

- Python 3.13
- MongoDB or MongoDB Atlas
- Visual Studio Code
- Git
- Google Gemini API credentials

### Step 1: Clone the Repository

```bash
git clone https://github.com/asrafathimabegum12-cloud/asra-ai-assistant.git
cd asra-ai-assistant
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Example configuration:

```env
MONGODB_URI=your_mongodb_connection_string
MONGODB_DB_NAME=Asra_ai_assistant
MONGODB_COLLECTION_NAME=user_profiles
GEMINI_API_KEY=your_gemini_api_key
```

Use the exact variable names configured in the backend. Keep API keys and database credentials private.

### Step 5: Start the Backend

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8018
```

Backend URL:

```text
http://127.0.0.1:8018
```

### Step 6: Start the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5501
```

Open the following URL:

```text
http://localhost:5501
```

---

## 9. Deployment

The application is deployed using Render.

### Deployment Process

1. Source code is maintained in GitHub.
2. The GitHub repository is connected to Render.
3. Render installs the required Python dependencies.
4. The FastAPI backend starts using the configured start command.
5. Environment variables are configured in Render.
6. The hosted application communicates with the backend and configured database services.

**Live Application:**

https://asra-ai-assistant.onrender.com/

---

## 10. Security and Configuration

The application uses environment variables to configure database connections and AI service credentials.

Important considerations:

- API credentials should not be committed to GitHub.
- Database connection strings should remain private.
- Environment-specific API URLs should be configured correctly.
- Backend APIs should validate incoming data.
- Database availability is required for persistent storage.

---

## 11. Future Enhancements

Potential improvements for future versions include:

- Advanced user authentication and account management.
- More personalized AI career recommendations.
- Expanded technical question banks.
- Enhanced resume scoring and ATS analysis.
- More detailed performance analytics.
- Advanced interview evaluation.
- Additional learning resources and integrations.
- Improved mobile responsiveness.

---

## 12. Project Conclusion

Asra's AI Assistant brings AI-powered learning, technical assessment, resume improvement, interview preparation, and career planning together in a single platform.

By combining Python, FastAPI, MongoDB, JavaScript, and Google Gemini AI, the project demonstrates the development of a full-stack AI-powered application.

The project aims to make career preparation more organized, accessible, and effective for students and job seekers.

---

## 13. Developer Information

**Developed By:** Asra Fathima

**Project Name:** Asra's AI Assistant

**GitHub:** https://github.com/asrafathimabegum12-cloud

**Live Application:** https://asra-ai-assistant.onrender.com/

**Technologies:** Python, FastAPI, MongoDB, HTML, CSS, JavaScript, Google Gemini AI.

---

**Asra's AI Assistant – Learn Smarter. Prepare Better. Build Your Career.**