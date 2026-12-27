import os 
import chromadb
import numpy as np 
from typing import List,Dict, Any

class VectorStore:

    def __init__(self,collection_name:str = 'suppliers',
                 persist_directory: str = 'chromadb'):
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        
        self._initialize_store()

    def _initialize_store(self):

        os.makedirs(self.persist_directory,exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=self.persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name= self.collection_name,
            metadata={
                "description": "Supplier records",
                "hnsw:space": "cosine"
            })
        
        
        print(f"Vector store initialized: {self.collection_name}")
        print(f"Existing documents: {self.collection.count()}")


    def add_documents(self,ids: List[str],documents: List[str],metadatas: List[Dict[str, Any]],embeddings: np.ndarray):

        if not (
            len(ids) == len(documents) ==
            len(metadatas) == len(embeddings)
        ):
            raise ValueError("All input lists must have equal lengths")

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate IDs found")

        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings.tolist()
        )

        print(f"Successfully stored {len(documents)} supplier records")
        print(f"Total records: {self.collection.count()}")