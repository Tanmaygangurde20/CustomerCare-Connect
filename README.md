# CustomerCare Connect - Intelligent Voice-Enabled Support Platform

CustomerCare Connect is a modern, responsive Flask-based web application that empowers organizations to set up automated, intelligent, and voice-interactive customer care systems. By utilizing Retrieval-Augmented Generation (RAG) powered by Google Gemini and LangChain, the platform allows businesses to upload their custom knowledge base (such as product documentation, FAQs, or policies) and immediately deploy an AI assistant capable of answering customer queries via text or speech.

---

## 🚀 Key Features

*   **Multi-Tenant Organization Support**: Different organizations can register under E-commerce, Telecom, or Tech Support categories, upload their respective documents, and operate isolated virtual assistants.
*   **Intelligent RAG Pipeline**:
    *   **Document Loading**: Loads and processes PDF, DOCX, and TXT files using `PyPDFLoader`.
    *   **Text Splitting**: Splits documents into semantic chunks using `RecursiveCharacterTextSplitter`.
    *   **Embeddings**: Generates vector representations using `GoogleGenerativeAIEmbeddings` (`models/embedding-001`).
    *   **Vector Database**: High-performance storage and retrieval powered by `Chroma`.
    *   **Generative QA**: Generates precise, contextual answers using Google's `gemini-2.5-pro` model.
*   **Interactive Voice & Text Assistant**:
    *   **Speech-to-Text (STT)**: Built-in voice recognition using the Web Speech API (`SpeechRecognition` browser API) for hands-free query input.
    *   **Text-to-Speech (TTS)**: Realistic audio feedback using Web Speech API synthesis (`window.speechSynthesis`) to speak answers back to the user.
*   **Premium Web Interface**:
    *   Responsive layouts built with modern typography, linear color gradients, and glassmorphism.
    *   Interactive UI elements with custom micro-animations, loading indicators, toast notifications, and animated floating backgrounds.

---

## 📂 Project Structure

```text
Final/
├── app.py                  # Core Flask server and LangChain RAG pipeline
├── .env                    # Environment variables (API keys, secrets)
├── requirements.txt        # Python dependency specifications (UTF-16LE encoded)
├── uploads/                # Directory where organization documentation is stored
└── templates/              # HTML frontend layouts and views
    ├── layout.html         # Base template with animation and navbar
    ├── index.html          # Portal landing page
    ├── organization.html   # Organization registration & document upload form
    ├── organization_success.html # Success page with sample predefined queries
    └── customer_care.html  # Voice-enabled customer care chat interface
```

---

## 🛠️ Setup & Installation

### 1. Prerequisites
Ensure you have **Python 3.9 or higher** installed on your system.

### 2. Clone and Navigate
Navigate to your project root directory:
```bash
cd "d:\VS CODE NEW\Call Agents\Final"
```

### 3. Create a Virtual Environment (Recommended)
Create and activate a virtual environment to manage dependencies:
```powershell
# On Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
Install the required packages:
```bash
pip install -r requirements.txt
```
*Note: Key packages installed include `Flask`, `langchain`, `langchain-chroma`, `langchain-google-genai`, `python-dotenv`, `pypdf`, `SpeechRecognition`, and `pyttsx3`.*

### 5. Configure Environment Variables
Create or edit the `.env` file in the root directory:
```env
SECRET_KEY=your_flask_secret_key
GOOGLE_API_KEY=your_gemini_api_key
```
> [!NOTE]
> For Google Gemini embedding and chat models to run successfully, ensure `GOOGLE_API_KEY` is correctly populated with your Google GenAI API credentials.

---

## 💻 Running the Application

Start the Flask development server:
```bash
python app.py
```
By default, the application will run at **`http://127.0.0.1:5000/`**.

---

## 📖 How to UseV

1.  **Register an Organization**:
    *   Navigate to **Get Started as Organization** from the Home Page.
    *   Enter your organization's name, select its category (E-commerce, Telecom, or Tech Support), and upload a documentation file (e.g., a PDF handbook).
    *   Submit the form. The system will slice the text, generate embeddings, insert them into the Chroma vector index, and present a completion screen with sample questions.
2.  **Access Customer Support**:
    *   Go to the Home Page and click **Call Customer Care**.
    *   Select the service type of the organization you registered.
    *   Start a conversation to enter the chat workspace.
    *   **Text Mode**: Type your questions into the chat bar and hit enter.
    *   **Voice Mode**: Click the microphone icon, speak your query, and the application will transcribe, submit, and read back the AI's response.

---

## ⚙️ RAG System Details

*   **Chunk Size**: 1000 characters.
*   **Search Type**: Similarity search with top-10 retrieved documents (`k=10`).
*   **Chat Prompt**: Configured to guide the model as a helpful, concise customer service assistant that gracefully falls back to suggesting a human representative if information is not found in the uploaded document.
