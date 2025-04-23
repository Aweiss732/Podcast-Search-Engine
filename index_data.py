import json
import os
import csv
import yaml
from elasticsearch import Elasticsearch, helpers

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

es = Elasticsearch(config["url"])
index_name = "podcast_transcripts"

def process_transcript(file_path, metadata):
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    episode_id = os.path.basename(file_path).split('.')[0]
    episode_metadata = metadata.get(episode_id, {})
    
    segment_id = 0
    for result in data.get('results', []):
        alternatives = result.get('alternatives', [])
        alternative = alternatives[0]
        if 'transcript' in alternative:
            words = alternative.get('words', [])
            if len(words) == 0:
                continue

            start_time = float(words[0]['startTime'].rstrip('s'))
            end_time = float(words[-1]['endTime'].rstrip('s'))

            word_details = []
            for word in words:
                word_details.append({
                    "word": word['word'],
                    "start_time": float(word['startTime'].rstrip('s')),
                    "end_time": float(word['endTime'].rstrip('s'))
                })
            
            yield {
                "_index": index_name,
                "_source": {
                    "show_uri": episode_metadata.get("show_uri"),
                        "show_id": episode_metadata.get("show_filename_prefix"),
                        "episode_id": episode_id,
                        "segment_id": segment_id,
                        "episode_uri": episode_metadata.get("episode_uri"),
                        "text": alternative['transcript'],
                        "words": word_details,
                        "start_time": start_time,
                        "end_time": end_time,
                        "episode_name": episode_metadata.get("episode_name"),
                        "episode_description": episode_metadata.get("episode_description"),
                        "show_name": episode_metadata.get("show_name"),
                        "show_description": episode_metadata.get("show_description"),
                        "publisher": episode_metadata.get("publisher"),
                        "language": episode_metadata.get("language"),
                        "rss_link": episode_metadata.get("rss_link"),
                        "duration": episode_metadata.get("duration")
                }
            }
        segment_id += 1

def load_metadata(metadata_path):
    metadata = {}
    
    with open(metadata_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            episode_id = row['episode_filename_prefix']
            metadata[episode_id] = {
                "show_uri": row.get("show_uri"),
                "show_name": row.get("show_name"),
                "show_description": row.get("show_description"),
                "publisher": row.get("publisher"),
                "language": row.get("language"),
                "rss_link": row.get("rss_link"),
                "episode_uri": row.get("episode_uri"),
                "episode_name": row.get("episode_name"),
                "episode_description": row.get("episode_description"),
                "duration": float(row['duration']) * 60,
                "show_filename_prefix": row.get("show_filename_prefix")
            }
    return metadata

def index_directory(root_dir, metadata):
    total = 0
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file.endswith('.json'):
                transcript_path = os.path.join(root, file)
                try:
                    completed, errors = helpers.bulk(es, process_transcript(transcript_path, metadata))
                    total += completed
                    #print(f"Indexed {completed} from {file}. Total count: {total}")
                except Exception as e:
                    print(f"Error indexing {file}: {str(e)}")


if __name__ == "__main__":
    metadata_path = config['metadata_path']
    transcripts_path = config['transcripts_path_1']

    metadata = load_metadata(metadata_path)
    print("lodaded metadata")
    
    index_directory(transcripts_path, metadata)
    print("indexed transcripts successfully")