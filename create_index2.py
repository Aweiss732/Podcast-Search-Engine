import yaml
from elasticsearch import Elasticsearch

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

es = Elasticsearch(config["url"])

index_name = "podcast_transcripts"

if es.indices.exists(index=index_name):
    es.indices.delete(index=index_name)
    print(f"Index '{index_name}' deleted")

    

mapping = {
    "mappings": {
        "properties": {
            "show_uri": {"type": "keyword"},
            "show_id": {"type": "keyword"},
            "show_name": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword"}}
            },
            "show_description": {"type": "text"},
            "publisher": {"type": "keyword"},
            "language": {"type": "keyword"},
            "rss_link": {"type": "keyword"},
            "episode_uri": {"type": "keyword"},
            "episode_id": {"type": "keyword"},
            "episode_name": {
                "type": "text",
                "fields": {"keyword": {"type": "keyword"}}
            },
            "episode_description": {"type": "text"},
            "duration": {"type": "float"},
            "episode_filename_prefix": {"type": "keyword"},
            "full_transcript": {"type": "text"},
            "clips": {
                "type": "nested",
                "properties": {
                    "start_time": {"type": "float"},
                    "end_time": {"type": "float"},
                    "duration": {"type": "float"},
                    "transcript": {"type": "text"}
                }
            }
        }
    }
}


es.indices.create(index=index_name, body=mapping)
print(f"Index '{index_name}' created")