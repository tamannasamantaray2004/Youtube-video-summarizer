# 🎥 YouTube Video Summarizer using Generative AI

## 📌 Project Overview

YouTube Video Summarizer is a Python-based application that uses Generative AI to convert lengthy YouTube videos into short, meaningful summaries.

The application retrieves the available video transcript and uses Google's Gemini API to generate a concise summary, helping users understand video content in less time.

## ✨ Features

- Accepts YouTube video URLs.
- Extracts available video transcripts.
- Generates AI-powered summaries using Google Gemini.
- Displays the original YouTube video.
- Provides key takeaways from the video.
- Allows users to download the generated summary.
- Provides an option to view the full transcript.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Frontend:** Streamlit
- **AI Model:** Google Gemini
- **API:** YouTube Transcript API
- **Libraries:** Google GenAI, Python-dotenv

## 📸 Application Screenshots

### Homepage

![Homepage](Homepage.png)

### Generated Summary

![Generated Summary 1](Summary%20(1).png)

![Generated Summary 2](Summary%20(2).png)

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/tamannasamantaray2004/youtube-video-summarizer.git
```

### 2. Navigate to the project directory

```bash
cd youtube-video-summarizer
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create an `api.env` file in the project directory and add:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Note:** Never upload your actual API key or `api.env` file to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

## 🚀 How It Works

1. Enter a valid YouTube video URL.
2. Click the Summarize button.
3. The application retrieves the available transcript.
4. Google Gemini processes the transcript.
5. The generated summary and key takeaways are displayed.
6. Download the summary or view the full transcript.

## 👩‍💻 Author

**Tamanna Samantaray**