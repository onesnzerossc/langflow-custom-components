from langflow.custom import Component
from langflow.io import MessageTextInput, Output, DropdownInput
from langflow.schema import Data

class HelloHowAreYou:
    def __init__(self, name, language):
        self.name = name
        self.language = language.lower()

    def _getGreeting(self):
        
        if self.language == "tamil":
            greeting = f"ஹலோ {self.name}! நீங்கள் எப்படி இருக்கிறீர்கள்?"    
        elif self.language == "spanish":
            greeting = f"Hola {self.name}!, ¿cómo estás?"
        elif self.language == "french":
            greeting = f"Bonjour {self.name}, comment vas-tu ?"
        else:
            greeting = f"Hello {self.name}! How Are you ?"
            
        return greeting 

class HelloWorldCustomComponent(Component):
    display_name = "Hello World"
    description = "Hello World Component"
    icon = "code"
    name = "HelloWorldCustomComponent"

    inputs = [        
        MessageTextInput(
            name="greeting_name",
            display_name="Greeting Name",
            info="This is a custom component Input",
            value="<name>",
            tool_mode=True, # enable tool mode
        ),
        DropdownInput(
            name="language", 
            display_name="Language", 
            options=["English", "Spanish", "Tamil"], 
            value="English"
        ),
    ]

    outputs = [
        Output(display_name="Output", name="output", method="run_model"),
    ]

    # initialize counters    
    def _pre_run_setup(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.iteration = 0
            
        # construct custom greetings object
        self.custom_greeting = HelloHowAreYou(self.greeting_name, self.language)
    
    def run_model(self) -> Data:        
        data = self._buildGreeting()
        
        # return the data object
        self.status = data
        
        return data        
        
    # output function
    def _buildGreeting(self) -> Data:
        # get custom greeting
        greeting = self.custom_greeting._getGreeting()
        
        # create a data object with the greeting
        data = Data(value=greeting)
        
        return data