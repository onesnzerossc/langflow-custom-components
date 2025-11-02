from langflow.custom import Component
from langflow.io import Output
from langflow.schema import DataFrame

### run -> langflow run --components-path /app/custom_components 

class HardCodedDataFrameComponent(Component):
    display_name = "Hard Coded DataFrame"
    description = "**Custom** - Gives Harcoded Values as a DataFrame"
    icon = "table"
    name = "HardCodedDataFrame"

    outputs = [
        Output(
            name="df_out",
            display_name="DataFrame Output",
            method="build_df"
        )
    ]

    def build_df(self) -> DataFrame:        
        rows = [
            {
                "title" : "Host an event beyond the main event: Apply to host a Side Event at TechCrunch Disrupt 2025",
                "url" : "https://techcrunch.com/2025/08/29/host-an-event-beyond-the-main-event-apply-to-host-a-side-event-at-techcrunch-disrupt-2025/",
                "published" : "Fri, 29 Aug 2025 15:00:00 +0000",
                "summary" : "A timeline of ChatGPT product updates and releases, starting with the latest, which we’ve been updating throughout the year."
            },
            {
                "title" : "Billionaire Ambani taps Google, Meta to build India’s AI backbone",
                "url" : "https://techcrunch.com/2025/08/29/billionaire-ambani-taps-google-meta-to-build-indias-ai-backbone/",
                "published" : "Fri, 29 Aug 2025 13:19:10 +0000",
                "summary" : "Reliance is launching a new subsidiary to drive India's AI ambitions, including a pending partnership with OpenAI."
            },
        ]

        df = DataFrame(rows)
        self.status = f"Built DataFrame with {len(rows)} rows."
        return df
