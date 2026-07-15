from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
import json

# Import RAG-related functions from your existing code
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import speech_recognition as sr
import pyttsx3

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'default-secret-key')

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# In-memory storage for organization data
organizations = {}
rag_chains = {}

# Allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Setup RAG Pipeline (modified from your existing code)
def setup_rag_pipeline(document_path, org_id):
    print(f"Setting up RAG pipeline for organization {org_id}...")
    # Load PDF
    loader = PyPDFLoader(document_path)
    data = loader.load()
    
    # Split data
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)
    docs = text_splitter.split_documents(data)
    print(f"Total number of documents: {len(docs)}")
    
    # Setup vector store
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 10})
    
    # Setup LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0.3, max_tokens=500)
    
    # Create RAG chain
    system_prompt = (
        "You are a helpful customer service assistant. "
        "Use the following pieces of retrieved context to answer "
        "the question. If you don't know the answer, say that you "
        "don't know and suggest contacting a human representative. "
        "Keep the answer concise but informative."
        "\n\n"
        "{context}"
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    # Store the RAG chain for this organization
    rag_chains[org_id] = rag_chain
    
    return True

# Sample predefined questions by organization type
predefined_questions = {
    'ecommerce': [
        "How do I track my order?",
        "What is your return policy?",
        "How can I get a refund?",
        "Do you ship internationally?",
        "How long does shipping take?"
    ],
    'telecom': [
        "How do I check my data balance?",
        "How can I port my number?",
        "What are your roaming charges?",
        "How do I activate a new SIM card?",
        "What plans do you offer?"
    ],
    'tech_support': [
        "How do I reset my password?",
        "My software is not working, what should I do?",
        "How do I update my device?",
        "Where can I download drivers?",
        "How do I set up my account?"
    ]
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/organization', methods=['GET', 'POST'])
def organization():
    if request.method == 'POST':
        org_type = request.form.get('organization_type')
        
        if 'document' not in request.files:
            return render_template('organization.html', error="No file part", org_type=org_type)
        
        file = request.files['document']
        
        if file.filename == '':
            return render_template('organization.html', error="No selected file", org_type=org_type)
        
        if file and allowed_file(file.filename):
            # Generate unique organization ID
            org_id = str(uuid.uuid4())
            
            # Save the document
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Store organization information
            organizations[org_id] = {
                'id': org_id,
                'type': org_type,
                'document_path': filepath,
                'name': request.form.get('organization_name', 'Unknown Organization'),
                'created_at': datetime.now().isoformat()
            }
            
            # Process the document and set up RAG
            setup_success = setup_rag_pipeline(filepath, org_id)
            
            if setup_success:
                return render_template(
                    'organization_success.html',
                    org_id=org_id,
                    org_type=org_type,
                    questions=predefined_questions.get(org_type, [])
                )
            else:
                return render_template('organization.html', error="Failed to process document", org_type=org_type)
        else:
            return render_template('organization.html', error="Invalid file type", org_type=org_type)
    
    return render_template('organization.html')

@app.route('/customer_care')
def customer_care():
    # Get all organization types from our in-memory storage
    org_types = list(set(org['type'] for org in organizations.values()))
    return render_template('customer_care.html', org_types=org_types)

@app.route('/select_organization', methods=['POST'])
def select_organization():
    data = request.json
    org_type = data.get('organization_type')
    
    # Find organizations matching the selected type
    matching_orgs = [org for org in organizations.values() if org['type'] == org_type]
    
    if not matching_orgs:
        return jsonify({'success': False, 'message': 'No organizations found for this type'})
    
    # For simplicity, select the first matching organization
    selected_org = matching_orgs[0]
    session['selected_org_id'] = selected_org['id']
    
    return jsonify({
        'success': True, 
        'organization': {
            'id': selected_org['id'],
            'name': selected_org['name'],
            'type': selected_org['type']
        }
    })

@app.route('/process_query', methods=['POST'])
def process_query():
    data = request.json
    query = data.get('query')
    org_id = session.get('selected_org_id')
    
    if not query:
        return jsonify({'success': False, 'message': 'Empty query'})
    
    if not org_id or org_id not in rag_chains:
        return jsonify({'success': False, 'message': 'No organization selected or RAG not set up'})
    
    try:
        # Get RAG chain for this organization
        rag_chain = rag_chains[org_id]
        
        # Process query through RAG
        response = rag_chain.invoke({"input": query})
        answer = response["answer"]
        
        return jsonify({
            'success': True,
            'answer': answer,
            'organization': organizations[org_id]['name']
        })
    except Exception as e:
        print(f"Error processing query: {str(e)}")
        return jsonify({
            'success': False,
            'message': f"Error processing your query: {str(e)}"
        })

if __name__ == '__main__':
    app.run(debug=True)