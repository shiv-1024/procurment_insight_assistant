from .embedding import Embedding_Manager
from .database import VectorStore

class RagRetriever:

    def __init__(self,database: VectorStore,embedding_manager: Embedding_Manager):
        self.database = database
        self.embedding_manager = embedding_manager

    def retrieve(self,query: str,top_k: int = 5,score_threshold: float = 0.0,where: dict = None):

        query_embedding = self.embedding_manager.generate_embedding([query])[0]

        try:
            results = self.database.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                where=where,
                include=["documents", "metadatas", "distances"]
            )

            retrieved_docs = []

            if results["ids"] and results["ids"][0]:

                for i, doc_id in enumerate(results["ids"][0]):

                    distance = results["distances"][0][i]

                    similarity_score = 1 - distance

                    if similarity_score >= score_threshold:

                        retrieved_docs.append({
                            "id": doc_id,
                            "content": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i],
                            "distance": distance,
                            "similarity_score": similarity_score,
                            "rank": i + 1
                        })

            print(f"Retrieved {len(retrieved_docs)} supplier records")

            return retrieved_docs

        except Exception as e:
            print(f"Error during retrieval: {e}")
            raise
