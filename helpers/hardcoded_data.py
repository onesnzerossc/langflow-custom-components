from langflow.custom import Component
from langflow.io import Output
from langflow.schema import Data

### run -> langflow run --components-path /app/custom_components 

class HardCodedDataComponent(Component):
    display_name = "Hard Coded Data"
    description = "**Custom** - Gives Harcoded Values as a Data"
    icon = "table"
    name = "HardCodedData"

    outputs = [
        Output(
            name="data_out",
            display_name="Data Output",
            method="build_data"
        )
    ]

    def build_data(self) -> Data:
        data_values = {
            "file_path": "/home/shiva/source/python/genai/langflow/1.5.1/tmp/ai_media/daily_news_digest_tech_article_20251102145530.png"
        }
        
        self.status = f"Built Data"
        return Data(data=data_values)
