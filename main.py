from typing import List
from crewai.flow.flow import Flow, listen, start, router, and_, or_
from crewai.agent import Agent
from crewai import LLM
from pydantic import BaseModel
from tools import web_search_tool

class BlogPost(BaseModel):
    title: str
    subtitle: str
    sections: List[str]


class Tweet(BaseModel):
    content: str
    hashtags: str


class LinkedInPost(BaseModel):
    hook: str
    content: str
    call_to_action: str 

class Score(BaseModel):
    score: int = 0
    reason: str = ""

class ContentPiplineState(BaseModel):

    #inpputs
    content_type: str = ""
    topic: str = ""
   
 
    #internal 
    max_length: int = 0
    score_value: int = 0
    research: str = ""
    score: Score | None = None

    #Content
    blog_post: BlogPost | None = None
    linkedin_post: LinkedInPost | None = None
    tweet_post: Tweet | None = None


class ContentPiplineFlow(Flow[ContentPiplineState]):

    @start()
    def init_pipline_state(self):

        if self.state.content_type not in ["tweet", "blog", "linkedin"]:
            raise ValueError("Content type is wrong")

        if self.state.topic == "":
            raise ValueError("Topic cant be blank")

        if self.state.content_type == "tweet":
            self.state.max_length = 150
        elif self.state.content_type == "blog":
            self.state.max_length = 800 
        elif self.state.content_type == "linkedin":
            self.state.max_length = 500


    @listen(init_pipline_state)
    def conduct_research(self):
        
        researcher = Agent(
            role="Head Researcher",
            backstory="You're like a digital detective who loves digging up fascinating facts and insights. You have a knack for finding the good stuff that others miss.",
            goal=f"Find the most interesting and useful info about {self.state.topic}",
            tools=[web_search_tool],
        )

        self.state.research = researcher.kickoff(f"Find the most interesting and useful info about {self.state.topic}")

    @router(conduct_research)
    def conduct_research_router(self):
        content_type = self.state.content_type
 
        if content_type == "tweet":
            return "make_tweet"
        elif content_type == "blog":
            return "make_blog"
        else:
            return "make_linkedin"

    @listen(or_("make_tweet", "remake_tweet"))
    def handle_make_tweet(self):

        tweet_post = self.state.tweet_post

        llm = LLM(model = "openai/o4-mini", response_format = Tweet)

        if tweet_post is None:
            self.state.tweet_post  = llm.call(
                f"""
                Make a tweet post on the topic {self.state.topic} using the following research:

                <research>
                ==========
                {self.state.research}
                ==========
                </research>
                """
            )
        else:
            self.state.tweet_post  = llm.call(
                f"""
                You wrote this tweet post on {self.state.topic}, but it does not have a good SEO score because of {self.state.score.reason}
                
                 Improve it.

                <tweet>  
                {self.state.tweet_post.model_dump_json()}
                </tweet>

                Use the following research.
 
                <research>
                ==========
                {self.state.research}
                ==========
                </research>
                """
            )

    
    @listen(or_("make_blog", "remake_blog_post"))
    def handle_make_blog(self):
        #if blog post has been made, show the old one to the ai and ask it to improve, else
        # just ask to create  
        print("Making blog post...")

    @listen(or_("make_linkedin", "remake_linkedin_post"))
    def handle_make_linkedin(self):
        #if linkedin post has been made, show the old one to the ai and ask it to improve, else
        # just ask to create  
        print("Making linkedin post...")
 
    @listen(handle_make_blog)
    def check_seo(self): 
        print(self.state.tweet_post)
        print("=========")
        print(self.state.research)
        print("checking Blog SEO")

    @listen(or_(handle_make_linkedin, handle_make_tweet))
    def check_virality(self):
        print("checking virality....")

    @router(or_(check_seo, check_virality))
    def score_router(self):

        content_type = self.state.content_type
        score = self.state.score_value

        if score >=7:
            return("check_passed")
        else:
            if content_type == "blog":
                return("remake_blog_post")
            elif content_type == "linkedin":
                return("remake_linkedin_post")
            else:
                return("remake_tweet")
    
 

    @listen("check_passed")
    def finalize_content(self):
        print("Finalizing content") 

  
flow = ContentPiplineFlow()

flow.kickoff(
    inputs={
        "content_type": "linkedin",
        "topic": " AI Dog Training",
    },
)