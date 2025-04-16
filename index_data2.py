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
    
    transcript_parts = []
    transcript_segments = []

    for result in data.get('results', []):
        alternatives = result.get('alternatives', [])
        alternative = alternatives[0]
        if 'transcript' in alternative:
            transcript_segment = alternative["transcript"]
            transcript_parts.append(transcript_segment)
            words = alternative.get('words', [])
            if len(words) == 0:
                continue

            start_time = float(words[0]['startTime'].rstrip('s'))
            end_time = float(words[-1]['endTime'].rstrip('s'))

            segment_information = {"start_time": start_time, "end_time": end_time, "transcript": transcript_segment, "duration": end_time - start_time }
            transcript_segments.append(segment_information)
    
    full_transcript = " ". join(transcript_parts)
    all_clips = combine_segments(transcript_segments, config["clip_duration"])

    yield {
        "_index": index_name,
        "_id": episode_id,
        "_source": {
            "show_uri": episode_metadata.get("show_uri"),
            "show_id": episode_metadata.get("show_filename_prefix"),
            "episode_id": episode_id,
            "episode_uri": episode_metadata.get("episode_uri"),
            "episode_name": episode_metadata.get("episode_name"),
            "episode_description": episode_metadata.get("episode_description"),
            "show_name": episode_metadata.get("show_name"),
            "show_description": episode_metadata.get("show_description"),
            "publisher": episode_metadata.get("publisher"),
            "language": episode_metadata.get("language"),
            "rss_link": episode_metadata.get("rss_link"),
            "duration": episode_metadata.get("duration"),
            "episode_filename_prefix": episode_metadata.get("episode_filename_prefix"),
            "full_transcript": full_transcript,
            "clips": all_clips

        }
    }

def combine_segments(segments, clip_duration):
    all_clips = []
    i = 0
    while i < len(segments):
        clip = segments[i].copy()
        current_duration = clip["duration"]
        j = i + 1
        while current_duration < clip_duration and j < len(segments):
            # Combine next segment into current clip
            clip["transcript"] += " " + segments[j]["transcript"]
            clip["end_time"] = segments[j]["end_time"]
            current_duration = clip["end_time"] - clip["start_time"]
            j += 1
        # Update duration of newly formed combined clip & add it
        clip["duration"] = current_duration
        all_clips.append(clip)
        i = j
    return all_clips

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
                "show_filename_prefix": row.get("show_filename_prefix"),
                "episode_filename_prefix": row.get("episode_filename_prefix")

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
                    print(f"Indexed {completed} from {file}. Total count: {total}")
                except Exception as e:
                    print(f"Error indexing {file}: {str(e)}")


if __name__ == "__main__":
    metadata_path = config['metadata_path']
    transcripts_path = config['transcripts_path']

    metadata = load_metadata(metadata_path)
    print("lodaded metadata")
    
    index_directory(transcripts_path, metadata)
    print("indexed transcripts successfully")