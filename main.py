from crewai.flow.flow import Flow, listen, start, router, and_, or_
from pydantic import BaseModel

class ContentPiplineState(BaseModel):

    content_type: str = ""
    topic: str = ""
 
    max_length: int = 0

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
            self.state.max_length = 500


    @listen(init_pipline_state)
    def conduct_research(self):
        print("Researching...")
        return True

    @router(conduct_research)
    def router(self):
        content_type = self.state.content_type

        if content_type == "tweet":
            return "make_tweet"
        elif content_type == "blog":
            return "make_blog"
        else:
            return "make_linkedin"

    @listen("make_tweet")
    def handle_make_tweet(self):
        print("Making tweet post...")
    
    @listen("make_blog")
    def handle_make_blog(self):
        print("Making blog post...")

    @listen("make_linkedin")
    def handle_make_linkedin(self):
        print("Making linkedin post...")

    @listen(handle_make_blog)
    def check_seo(self):
        print("checking Blog SEO")

    @listen(or_(handle_make_linkedin, handle_make_tweet))
    def check_virality(self):
        print("checking virality....")

    @listen(or_(check_seo, check_virality))
    def finalize_content(self):
        print("Finalizing content") 

  
flow = ContentPiplineFlow()
flow.plot()
 