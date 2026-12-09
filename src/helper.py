import os
from git import Repo
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers import LanguageParser
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_classic.memory import ConversationSummaryMemory
from langchain_text_splitters import Language
from langchain_text_splitters import PythonCodeTextSplitter
from langchain_classic.chains import ConversationalRetrievalChain
from src.prompt import qa_prompt
import logging
from dotenv import load_dotenv
load_dotenv()
os.environ["PINECONE_API_KEY"] = os.getenv("PINECONE_API_KEY")
logging.basicConfig(level=logging.INFO,format="%(asctime)s - %(levelname)s - %(message)s",datefmt="%Y-%m-%d %H:%M:%S",)

repo_path = "test_repo/"
index_name = 'sourcecodeanalysis'

def load_repo_to_directory(repo_url: str):
    """this function is used to load the repo to the directory"""
    try:    
        rep = Repo.clone_from(repo_url, to_path=repo_path)
    except Exception as e:
        logging.info(f"exception occured ie : {e}")

def document_loader():
    """this function is used to load the document based on given to the repo path"""
    try:
        loader = GenericLoader.from_filesystem(repo_path, glob= "**/*.py", suffixes=[".py"], parser = LanguageParser(language=Language.PYTHON, parser_threshold=500))
        documents = loader.load()
        return documents
    except Exception as e:
        logging.info(f"exception occured ie : {e}")


def doc_to_text_split():
    """this function is used to convert the doc_to_text_embedding_converter"""
    try:
        documents = document_loader()
        text_splitter = PythonCodeTextSplitter(chunk_size=500,chunk_overlap=20)
        text_chunks = text_splitter.split_documents(documents)
        return text_chunks
    except Exception as e:
        logging.info(f"exception occured ie : {e}")

def load_llm_model():
    """this function is used to load the load_llm_model"""
    try:
      llm = ChatOllama(
            model="qwen3.5:0.8b",
            base_url="http://localhost:11434",
            temperature=0,
            num_ctx=8192,
            num_predict=300,
            reasoning=False,                   # same as "think": false
        )
      return llm
    except Exception as e:
        logging.info(f"exception occured ie : {e}")

def load_embedding_model():
    """this function is used to load the load_llm_model"""
    try:
        embedding = OllamaEmbeddings(
            model="nomic-embed-text",          # run `ollama pull nomic-embed-text` once
            base_url="http://localhost:11434",
        )
        return embedding
    except Exception as e:
        logging.info(f"exception occured ie : {e}")

def answer_query(query:str):
    """this function is used to answer the query"""
    try:
        embedding = load_embedding_model()
        llm = load_llm_model()
        docsearch = PineconeVectorStore.from_existing_index(
                        index_name=index_name,
                        embedding=embedding,
                    )
        retriver = docsearch.as_retriever(search_kwargs={"k": 5})

        memory = ConversationSummaryMemory(llm=llm,memory_key="chat_history", return_messages=True,output_key="answer")

        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=retriver,
            memory=memory,
            return_source_documents=True,
            combine_docs_chain_kwargs={
                "prompt": qa_prompt
            }
        )

        response = qa_chain.invoke({
            "question": query
        })

        print(response["answer"])
        return response["answer"]
    
    except Exception as e:
        logging.info(f"exception occured ie : {e}")

answer_query("Explain the initiate_data_transformation function in detail.")