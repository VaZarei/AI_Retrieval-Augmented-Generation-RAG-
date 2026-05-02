from llama_index.llms.ollama import Ollama

# install ollama model: docker exec -it ollama_container ollama run llama3.2:1b
# checking the ollama models list : docker exec -it ollama_container ollama list

def generate_description(text_input):
    # Connect to the Ollama container using the service name defined in docker-compose
    llm = Ollama(
        model="llama3.2:1b", 
        base_url="http://ollama:11434", 
        request_timeout=120.0
    )
    
    # Prompt template - Instructions are in English for better LLM performance
    eng_prompt = """You are generating metadata for vector search.

                    Task:
                    Summarize the following text into a short, search-optimized description.

                    Rules:
                    - Max 30 words
                    - Use clear, factual language
                    - Include key entities, topics, and intent
                    - Avoid filler words
                    - No explanation
                    - Return ONLY valid JSON. No extra text.
                    Output format (strict JSON):
                    {
                    "description": "..." 
                    }

                    Text:
                 """
    prompt = f"{eng_prompt} {text_input}"
    
    try:
        print("Processing request with Ollama...")
        response = llm.complete(prompt)
        return response.text
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"

# Sample technical text (Oil & Gas context)
sample_text = """
84% of the public agree the NHS has a funding problem, and 48% would support the government choosing to increase taxes to spend more on the NHS. People with the highest income are significantly more likely to say that they would support the government increasing taxes to spend more on the NHS (62% of the highest income quartile agree).

Other key findings in 2023
Satisfaction with the NHS overall in 2023
Satisfaction with the NHS was low across all population groups in 2023. 
In 2023, there were no statistically significant differences in satisfaction between supporters of the two main political parties. 
Of those who were satisfied with the th the NHS overall in 2023
Satisfaction with the NHS was low across all population groups in 2023. 
In 2023, there were no statistically significant differences in satisfaction between supporters of the two main political parties. 
Of those who were satisfied with the th the NHS overall in 2023
Satisfaction with the NHS was low across all population groups in 2023. 
In 2023, there were no statistically significant differences in satisfaction between supporters of the two main political parties. 
Of those who were satisfied with the NHS, the top reason was because NHS care is free at the point of use (66%), followed by there are a good range of services and treatments available (53%) and the quality of NHS care (52%). 
Satisfaction with social care services in 2023.
13% of respondents said they were satisfied with social care. This is the lowest level of satisfaction recorded since the survey began. 57% were dissatisfied with social care. 
The top reason for dissatisfaction with social care was pay, working conditions and training for social care workers not being adequate (57%), closely followed by people not getting all the social care they need (56%) and there not being enough support for unpaid carers (49%). 
Satisfaction with different NHS services in 2023
34% said they were satisfied with GP services; the lowest level of satisfaction recorded since the survey began. Since 2019, satisfaction with GP services has fallen by 34 percentage points. 
Satisfaction with NHS dentistry services fell to a record low of 24% in 2023 and dissatisfaction increased to a record high of 48%. 
35% said they were satisfied with inpatient services; no change from the previous year. 44% said they were satisfied with outpatient services, down 1 percentage point from 2022. Both services remain at record low levels of satisfaction. 
31% said they were satisfied with A&E services, up 1 percentage point on the previous year, although this is not a statistically significant change. 
Respondents who had used or had contact with a service were more likely to have an opinion of it one way or the other, compared with those who had not had contact with the service.
Further insights and analysis
There are interesting comparisons between the findings over the past few years and a previous period of low satisfaction.
When satisfaction with the NHS overall fell in the mid-1990s (dropping to 34% in 1997), satisfaction with individual services remained relatively high (for example, more than 70% of respondents were satisfied with GP services during this period). In the latest results, both satisfaction with the NHS overall and satisfaction with individual services are at record lows (satisfaction with GP services is currently at 34%). 
Another difference is that in the years leading up to the election in 1997, Conservative supporters were significantly more satisfied with the NHS overall than Labour supporters. As we approach an election in 2024, low levels of satisfaction with the NHS overall are now more consistent across the political divide.
The new government in 1997 initially boosted overall satisfaction levels but satisfaction levels then fell again. It was only when significant investment and reform were put in place in the early 2000s that satisfaction levels rose consistently year on year, reaching a high of 70% in 2010. 
What is the BSA?
The British Social Attitudes (BSA) survey is a ‘gold standard’ nationally representative survey that uses a robust methodology to explore public views on a wide range of issues. The King’s Fund and the Nuffield Trust jointly sponsored the 2023 BSA survey attitudes to health and care questions reported here.

Sample size is 1,206 for individual NHS services and 3,374 for NHS overall and social care.
The King’s Fund and Nuffield Trust analysis of NatCen’s BSA survey data
Satisfaction with all NHS and social care services hit record lows in 2022 and 2023, and dissatisfaction has hit record highs. Satisfaction levels were lowest for social care services, at just 13%.
The top reasons for dissatisfaction with the NHS have consistently been waiting times, staff shortages and funding
Chart
•	27/03/2024
Inequalities in care
The NHS aims to provide a comprehensive service to everybody, irrespective of status, but there are unjust and deep-rooted differences in the quality and experience of care for different social groups that need to be resolved in an equitable way. Identifying and fixing these issues is highly complex and requires clear thinking and sustained action.       


"""

# Execution
if __name__ == "__main__":
    result = generate_description(sample_text)
    print("\n--- Model Response ---")
    print(result)