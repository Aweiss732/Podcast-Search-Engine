from elasticsearch import Elasticsearch
import time
import yaml


class Searcher:
    def __init__(self, path):
        self.index_name = path
        with open("config.yaml", "r") as f:
            config = yaml.safe_load(f)

        self.client =  Elasticsearch(config["url"])

    def build_fuzzy_phrase_query(self, text, field="text", fuzziness="AUTO", slop=0, in_order=True):
        words = text.strip().split()

        clauses = []
        for word in words:
            clause = {
                "span_multi": {
                    "match": {
                        "fuzzy": {
                            field: {
                                "value": word,
                                "fuzziness": fuzziness
                            }
                        }
                    }
                }
            }
            clauses.append(clause)

        query = {
            "query": {
                "span_near": {
                    "clauses": clauses,
                    "slop": slop,
                    "in_order": in_order
                }
            }
        }

        return query

    def search(self, query, number_of_results=20, type="multi_search"):
        if type == "intersection":
            # result = self.client.search(index=self.index_name, body={
            #     "from": 0,
            #     "size": number_of_results, # how many results to view
            #     "query": {
            #         "multi_match": {
            #             "query": query,
            #             "fields": [
            #                 # "episode_description^0.2" ,
            #                 "text"
            #             ],
            #             "operator": "and"
            #         }
            #     }
            # })


            """ result = self.client.search(index=self.index_name,
                                        body={
                                            "from": 0,
                                            "size": number_of_results,
                                            "query": {
                                                "bool": {"must": [{"match": {"text": term}} for term in query.split()]}}
                                        }
                                        ) """
            
            result = self.client.search(index=self.index_name,
                                        body={
                                            "from": 0,
                                            "size": number_of_results, # how many results to view
                                            "query": {
                                                "match": {
                                                "text": {
                                                    "query": query,
                                                    "operator": "and",
                                                }
                                                }
                                            }
                                            }
                                        )
                                       
            return result
        elif type == "fuzziness":
            # result = self.client.search(index=self.index_name, body={
            #     "from": 0,
            #     "size": number_of_results,
            #     "query": {
            #         "multi_match": {
            #             "query": query,
            #             "fields": [
            #                 "episode_description^0.2",
            #                 "text"
            #             ],
            #             "fuzziness": "AUTO"
            #         }
            #     }
            # })
            # return result
            dsl = self.build_fuzzy_phrase_query(query)

            result = self.client.search(index=self.index_name, body=dsl)
            return result
        elif type == "phrase":
            # result = self.client.search(index=self.index_name, body={
            #     "from": 0,
            #     "size": number_of_results,
            #     "query": {
            #         "multi_match": {
            #             "query": query,
            #             "fields": [
            #                 #"episode_description^0.2",
            #                 "text"
            #             ],
            #             "type": "phrase"
            #         }
            #     }
            # })
            result = self.client.search(
                index=self.index_name,
                body={
                    "from": 0,
                    "size": number_of_results,
                    "query": {
                        "match_phrase": {
                            "text": query
                        }
                    }
                }
            )

            return result

        elif type == "union":
            result = self.client.search(index=self.index_name, body={
                "from": 0,
                "size": number_of_results, # how many results to view
                "query": {
                    "multi_match": {
                        "query": query,
                        "fields": [
                            # "episode_description^0.2" ,
                            "text"
                        ]
                    }
                }
            })
            return result


    def get_document(self, episode_id, segment_id):
        result = self.client.search(index=self.index_name, body={
        "from": 0,
        "size": 200,
        "query": {
            "bool": {
                "must": [
                    { "match": { "episode_id": episode_id } },
                    { "match": { "segment_id": segment_id } }
                ]
            }
        }
    })
        return result
    
    def complete_segment(self, result, seconds=120.0):
        """
        Return the list of completed results
        """

        completed = []
        hits = result['hits']['hits']
        
        i = 0
        while i < len(hits):
            hit = hits[i]
            episode_id = hit["_source"].get("episode_id")
            segment_id = hit["_source"].get("segment_id")
            segment = hit["_source"].get("text", "")
            total_time = float(hit["_source"].get("end_time")) - float(hit["_source"].get("start_time"))
           
           # We go through the results and merge those that belong
           # to the same episode
            j = 1 # index for the segments id
            next_hit = self.get_document(episode_id, segment_id + j)['hits']['hits']
            
            while(len(next_hit)>0): # if not, there are not more segments in the episode
                next_hit = self.get_document(episode_id, segment_id + j)['hits']['hits']
                if len(next_hit)>0:
                    next_hit = next_hit[0]
                else:
                    break
                #print(next_hit)
                time_to_add = float(next_hit['_source'].get("end_time")) - float(next_hit['_source'].get("start_time"))
                
                # Adding an entire segment would go over 120 secs
                # so we add words until we reach 120 secs and after that
                # we add words until the sentence is finished
                if  total_time + time_to_add > seconds:
                    word_list = next_hit["_source"].get("words", [])
                    sentence_to_finish = False
                    for w in word_list:
                        segment += " " + w['word']
                        total_time += w['end_time'] - w['start_time']
                        if sentence_to_finish==False and total_time>=seconds:
                            sentence_to_finish = True
                            #segment += " TO FINSIH "
                        if sentence_to_finish == True and ( w['word'] == "." or w['word'] == ";" or w['word'] == "!" or w['word'] == "?" or any(c in w['word'] for c in [".", "!", "?", ";"])):
                            #TODO: add ','?
                            break
                    break 
                
                
                else:
                    segment += " " + next_hit["_source"].get("text", "")
                    total_time += time_to_add             
                
                j += 1

            # Create and set the text for the clip
            if total_time >= seconds*3/4:
                clip = N_clip(episode_id)
                clip.text = segment.strip()
                clip.time = total_time
                clip.score *= hit['_score'] 
                clip.start_time =  hit['_source'].get("start_time")
                clip.end_time = clip.start_time + clip.time
                clip.episode_name = hit["_source"].get("episode_name")
                clip.show_name = hit["_source"].get("show_name")
                clip.show_description = hit["_source"].get("show_description")
                
                completed.append(clip)
            i += 1  # Move to the next result
        
        return completed


    def rerank_result(self, clips, time_boost = 0.1):
        """
        Rerank the completed segments
        """
        # TODO: does this make sense?
        # TODO: maybe better to rank directly using the whole episode lenght?
        return sorted(clips, key=lambda clip: (clip.score + clip.time*time_boost), reverse = True)


    
    def print_search(self, result):

        j = 0
        for i in result:
            print("----------------------c-----------------------------")
            print("PODCAST ", j)
            print("TRANSCRIPT:\n",i.text)
            print("SEGMENT DURATION:", int(round(i.time, 0)), "secs")
            print("SCORE:", round(i.score, 10))
            print("id ", i.show_id)
            
            j+=1   

    def print_raw_search(self, result):
        print("Got %d Hits:" % result['hits']['total']['value'])
        i = 0
        for hit in result['hits']['hits']:
            print("PODCAST ", i,    "--------------------------------")
            print("")
            print("EPISODE DESCRIPTION:\n","%(episode_description)s" % hit["_source"])
            print("")
            print("TRANSCRIPT:\n","%(text)s" % hit["_source"])
            print("\n\n")
            i+=1

class N_clip:
    """
    Helper class to save the post-processed results 
    """
    def __init__(self, id):
        self.show_id = id
        self.text = None
        self.show_description = None
        self.time = None
        self.score = 1.0
        self.show_name = None
        self.episode_name = None
        self.start_time = None
        self.end_time = None
    
    def set_text(self, text):
        self.text = text

    def set_time(self, time):
        self.time = time

    def set_show_description(self, text):
        self.show_description = text

    def set_show_name(self, show_name):
        self.show_name = show_name

    def set_episode_name(self, episode_name):
        self.episode_name = episode_name

    def set_start_end_time(self, start, end):
        self.start_time = start
        self.end_time = end
    


if __name__ == "__main__":
    path = "podcast_transcripts"
    searcher = Searcher(path)

    query = ""
    while(True):
        print("Enter your query: ")
        query = input()
        if query == "EXIT":
            break
        start = time.time()
        result = searcher.search(query, type= "union")
        #result = searcher.search(query, type="phrase")
        completed = searcher.complete_segment(result)
        #completed = searcher.rerank_result(completed)
        searcher.print_search(completed)
        end = time.time()
        print("\nSearch time:", end-start)









# old search function
"""
def complete_segment(self, result, seconds=120.0):
       
        completed = []
        hits = result['hits']['hits']
        
        
        i = 0
        while i < len(hits):
            hit = hits[i]
            episode_id = hit["_source"].get("episode_id")
            segment = hit["_source"].get("text", "")
            total_time = float(hit["_source"].get("end_time")) - float(hit["_source"].get("start_time"))
            for j in range(i + 1, len(hits)):
                next_hit = hits[j]
                time_to_add = float(next_hit["_source"].get("end_time")) - float(next_hit["_source"].get("start_time"))
                
                if next_hit["_source"].get("episode_id") == episode_id and total_time + time_to_add > seconds and  abs(seconds - time_to_add) > abs(120 - total_time):
                    break # Stop if more than 2 minutes and adding a new segment would be "too much"
                
                elif next_hit["_source"].get("episode_id") == episode_id and total_time + time_to_add > seconds and  abs(seconds - time_to_add) < abs(120 - total_time):
                    # Stop if more than 2 minutes but add the new segment
                    segment += " " + next_hit["_source"].get("text", "")
                    total_time += time_to_add
                    segment += " " +str(time_to_add)
                    break
                
                if next_hit["_source"].get("episode_id") == episode_id :
                    segment += " " + next_hit["_source"].get("text", "")
                    total_time += time_to_add    
                    segment += " " +str(time_to_add )           
                
                else:
                    break  # Stop if we encounter a segment from a different episode

            # Create and set the text for the clip
            clip = N_clip(episode_id)
            clip.set_text(segment.strip())
            clip.set_time(total_time)
            
            completed.append(clip)
            i += 1  # Move to the next result
        
        return completed
        """

