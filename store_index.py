import os
from pinecone import Pinecone, ServerlessSpec
from src.helper import load_repo_to_directory, document_loader, doc_to_text_split,load_embedding_model,index_name
from dotenv import load_dotenv
load_dotenv()

pc = Pinecone(api_key=os.environ['PINECONE_API_KEY'])



url = "https://github.com/banothanil1/Network-Security.git"

load_repo_to_directory(url)
documents = document_loader()
text_chunks = doc_to_text_split()
embedding = load_embedding_model()

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=768,
        metric='cosine',
        spec=ServerlessSpec(
            cloud='aws',
            region='us-east-1'
        )
    )

all_embeddings = []
for i in range(0, len(text_chunks), 10):
    batch = [
        doc.page_content
        for doc in text_chunks[i:i+10]
    ]
    result = embedding.embed_documents(batch)
    all_embeddings.extend(result)
    print(f"Processed {i+len(batch)}/{len(text_chunks)}")

vectors = []
for i, (doc, emb) in enumerate(zip(text_chunks, all_embeddings)):
    vectors.append({
        "id": str(i),
        "values": emb,
        "metadata": {
            "text": doc.page_content,
            **doc.metadata
        }
    })

index = pc.Index(index_name)
index.upsert(
    vectors=vectors,
    batch_size=100
)

print("Successfully uploaded to Pinecone!")