import os
import anthropic
import pandas as pd

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


df = pd.read_csv("titanic.csv")

def df_summary(df):
    return f"""Dataset shape: {df.shape[0]} rows, {df.shape[1]} columns
Columns: {', '.join(df.columns.tolist())}
First 3 rows:
{df.head(3).to_string()}
Basic stats:
{df.describe().to_string()}"""

summary = df_summary(df)
print("Dataset loaded!")
print(summary[:300])

def ask_data(question):
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=f"""You are a data analyst assistant.
The user has a dataset with this structure:

{summary}

Answer questions about it clearly and concisely.""",
        messages=[{"role": "user", "content": question}]
    )
    return response.content[0].text

print("\nAsking Claude about the data...\n")
print(ask_data("What are the most important factors that likely predicted survival?"))

conversation = []

def chat_with_data(user_msg):
    conversation.append({"role": "user", "content": user_msg})
    
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        system=f"You are a data analyst. Dataset:\n{summary}",
        messages=conversation
    )
    
    reply = response.content[0].text
    conversation.append({"role": "assistant", "content": reply})
    return reply

# Test multi-turn memory
print(chat_with_data("What was the overall survival rate?"))
print("\n---\n")
print(chat_with_data("What percentage of that were women?"))

def generate_report():
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": f"""Write a professional data analysis report in markdown.
Include:
- Executive summary (3 sentences)
- Key findings (bullet points with numbers)
- Top 3 insights with business implications
- One recommended action
- A section called 'Data Quality Notes'

Dataset: {summary}"""}]
    )
    
    report = response.content[0].text
    with open("titanic_report.md", "w") as f:
        f.write(report)
    print("Report saved to titanic_report.md!")
    return report

generate_report()