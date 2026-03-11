from crewai.flow.flow import Flow, listen, start, router, and_, or_
from pydantic import BaseModel

class MyFirstFlowState(BaseModel):

    user_id: int = 1
    isAdmin: bool = False

class MyFirstFlow(Flow[MyFirstFlowState]):

    @start()
    def first(self):
        self.state.user_id = 1
        print("Hello")

    @listen(first)
    def second(self):
        print(self.state.user_id)
        print("world")

    @listen(first)
    def third(self):
        self.state.user_id = 2
        print("!")

    @listen(and_(second, third))
    def final(self):
        print(":)")

    @router(final)
    def route(self):
        if self.state.isAdmin:
            return "even"
        else:
            return "odd"

    @listen("even")
    def handle_even(self):
        print("even")

    @listen("odd")
    def handle_odd(self):
        print("odd")
 

flow = MyFirstFlow()

flow.plot()

flow.kickoff()



