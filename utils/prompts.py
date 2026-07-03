"""
Prompt templates for ResearchPilot AI's three agents.

Kept in one place so tone/structure can be tuned without touching agent
logic, and so researcher.py / critic.py / writer.py stay focused on the
LLM call itself.
"""


def researcher_prompt(topic: str) -> str:
    return f"""You are a professional research assistant.

Research the topic below and provide:

1. Introduction
2. Key Points
3. Advantages
4. Challenges
5. Future Scope

Topic:
{topic}

Keep the response clear and well structured.
"""


def critic_prompt(research_notes: str) -> str:
    return f"""You are an expert research reviewer.

Review the following research notes.

Research Notes:
{research_notes}

Provide:

1. Strengths
2. Missing Information
3. Suggestions for Improvement

Keep the review concise and professional.
"""


def writer_prompt(research_notes: str, critique: str) -> str:
    return f"""You are a professional report writer.

Using the research notes and critique below, create a polished report.

Research Notes:
{research_notes}

Critique:
{critique}

Write the report with the following sections:

# Title

# Introduction

# Main Discussion

# Advantages

# Challenges

# Conclusion

# References

Keep the report professional and well formatted.
"""
