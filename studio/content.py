"""All the words that appear inside the drawings. Change them here, then run build.py."""

NAME = "Rouaa Guesmi"
ROLES = [
    "AI Engineer",
    "Machine Learning Researcher",
    "Agentic AI Developer",
    "Generative AI Engineer",
    "Building Intelligent Systems",
]
MOTTO = ["Engineering intelligence.", "Exploring possibilities.", "Building what comes next."]
CLOSING = ["Still exploring.", "Still building.", "Still questioning."]

SECTIONS = [("about", "About"), ("universe", "Technical universe"), ("projects", "Projects"), ("activity", "Activity")]

# (icon name in icons.json, label). Two lines of a category name are split with "|".
UNIVERSE = [
    ("Languages and| backend", [("python", "Python"), ("fastapi", "FastAPI"), ("flask", "Flask"), ("django", "Django"), ("dotnet", ".NET")]),
    ("Machine and| deep learning", [("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("keras", "Keras"), ("scikitlearn", "scikit-learn"), ("opencv", "OpenCV")]),
    ("Generative AI| and LLMs", [("langchain", "LangChain"), ("ollama", "Ollama"), ("huggingface", "Hugging Face"), ("chroma", "ChromaDB")]),
    ("Agents and| automation", [("langgraph", "LangGraph"), ("modelcontextprotocol", "MCP"), ("apacheairflow", "Airflow"), ("githubactions", "GitHub Actions")]),
    ("Data and| infrastructure", [("docker", "Docker"), ("kubernetes", "Kubernetes"), ("mlflow", "MLflow"), ("redis", "Redis"), ("neo4j", "Neo4j")]),
    ("Frontend| and tools", [("react", "React"), ("nextdotjs", "Next.js"), ("typescript", "TypeScript"), ("tailwindcss", "Tailwind"), ("git", "Git")]),
]

PROJECTS = [
    dict(id="custos", name="CUSTOS", lead=True, flip=False,
         text="A security analyst that runs on your own machine: six agents investigate your logs, and a person approves every response.",
         tech=["LangGraph", "FastAPI", "scikit-learn", "Ollama", "Next.js"]),
    dict(id="horus", name="Horus Library", lead=True, flip=True,
         text="A research knowledge graph that traces where ideas come from. Links proposed by an agent stay hypotheses until you accept them.",
         tech=["FastAPI", "NetworkX", "Neo4j", "MCP", "React"]),
    dict(id="pneumatect", name="PneumaTect", lead=False, flip=False,
         text="Deep learning that finds and classifies lung nodules in 3D CT scans. Built by a team of five at ESPRIT; I worked on data engineering and data science.",
         tech=["PyTorch", "TensorFlow", "SimpleITK", "FastAPI"]),
    dict(id="finllm", name="FinLLM", lead=False, flip=False,
         text="A private financial assistant that sends each question to your documents or to live market data, then answers locally.",
         tech=["LangChain", "ChromaDB", "Ollama", "FastAPI", "Docker"]),
    dict(id="autogpt", name="AutoGPT+", lead=False, flip=False,
         text="A local team of agents that plans, researches, codes and writes reports, with a shared memory of past results.",
         tech=["LangGraph", "LangChain", "ChromaDB", "Ollama", "FastAPI"]),
]

LINKS = [("linkedin", "LinkedIn"), ("portfolio", "Portfolio"), ("email", "Email"), ("github", "GitHub")]

# About section ------------------------------------------------------------
ABOUT = [
    "I'm an AI engineer based in Tunisia. I build systems that retrieve, reason and act, and I care about what happens after the demo: can you check what the system did, and why it did it?",
    "That question shapes my projects. In CUSTOS, rules and analytics make the decisions and the language model only explains them. In Horus Library, every link records where it came from and how certain it is.",
]
FOCUS = [
    ("Machine learning", "Training, evaluation and anomaly detection on real, messy data"),
    ("Generative AI and LLMs", "Local models with Ollama, QLoRA fine-tuning, checks on what a model claims"),
    ("RAG architectures", "Hybrid keyword and vector search, with knowledge graphs when links matter"),
    ("Agentic AI", "LangGraph workflows, tool calling, and a human gate before any action"),
    ("Deep learning and computer vision", "3D U-Net with attention for nodule detection in CT scans"),
    ("Automation and AI infrastructure", "FastAPI services, Docker, Airflow pipelines, MLflow, CI/CD"),
]
