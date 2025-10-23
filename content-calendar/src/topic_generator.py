"""
AI Topic Generation Engine

Uses Claude API to generate video topic ideas based on industry,
services, brand positioning, and target audience.
"""

import os
import json
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import anthropic


@dataclass
class TopicIdea:
    """Represents a single video topic idea"""
    title: str
    category: str  # educational, how-to, problem-solving, seasonal, promotional
    hook: str
    keywords: List[str]
    priority: str  # high, medium, low
    target_audience: str
    description: Optional[str] = None
    estimated_length: int = 60  # seconds
    funnel_stage: Optional[str] = None  # awareness, consideration, decision, retention


class TopicGenerator:
    """
    Generates video topic ideas using Claude AI.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the topic generator.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate_topics(
        self,
        industry: str,
        services: List[str],
        brand_info: Dict,
        count: int = 100,
        seasonal_context: Optional[List[Dict]] = None
    ) -> List[TopicIdea]:
        """
        Generate video topic ideas using Claude API.

        Args:
            industry: Industry type (hvac, plumbing, electrical, medspa)
            services: List of services offered
            brand_info: Dictionary with business_name, positioning, target_audience, etc.
            count: Number of topics to generate
            seasonal_context: Optional seasonal events/timing

        Returns:
            List of TopicIdea objects
        """
        prompt = self._build_prompt(industry, services, brand_info, count, seasonal_context)

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=8000,
                temperature=1.0,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse the response
            content = response.content[0].text
            topics = self._parse_topics(content, industry, brand_info)

            return topics[:count]

        except Exception as e:
            raise Exception(f"Error generating topics: {str(e)}")

    def _build_prompt(
        self,
        industry: str,
        services: List[str],
        brand_info: Dict,
        count: int,
        seasonal_context: Optional[List[Dict]]
    ) -> str:
        """Build the prompt for Claude"""

        services_str = "\n".join([f"- {service}" for service in services])

        seasonal_info = ""
        if seasonal_context:
            seasonal_info = "\n\nSEASONAL OPPORTUNITIES (prioritize these):\n"
            for event in seasonal_context[:10]:
                seasonal_info += f"- {event.get('event', '')}: {event.get('description', '')} "
                seasonal_info += f"(Urgency: {event.get('urgency', 'medium')})\n"

        prompt = f"""You are an expert content strategist specializing in video marketing for {industry} businesses.

Generate {count} video topic ideas for the following business:

BUSINESS INFORMATION:
- Business Name: {brand_info.get('business_name', 'the business')}
- Industry: {industry}
- Brand Positioning: {brand_info.get('positioning', 'professional and reliable')}
- Target Audience: {brand_info.get('target_audience', 'homeowners 30-65 years old')}
- Location: {brand_info.get('location', 'United States')}

SERVICES OFFERED:
{services_str}
{seasonal_info}

REQUIREMENTS:
Generate exactly {count} unique video topic ideas. For each topic, provide:

1. **Title**: Engaging, SEO-friendly title (50-70 characters)
2. **Category**: One of: educational, how-to, problem-solving, seasonal, promotional
3. **Hook**: First line to grab attention (1 sentence, compelling question or statement)
4. **Keywords**: 3-5 keywords for SEO and stock footage (comma-separated)
5. **Priority**: high, medium, or low (based on search interest and business impact)
6. **Target Audience**: Who this video is for
7. **Description**: 1-2 sentence description of video content
8. **Funnel Stage**: awareness, consideration, decision, or retention

CATEGORY DISTRIBUTION (aim for these percentages):
- 40% Educational: Explain concepts, build trust, establish expertise
- 30% Problem-solving: Answer specific customer pain points and issues
- 20% Seasonal: Timely content relevant to season/weather/holidays
- 10% Promotional: Services, differentiators, special offers

CONTENT GUIDELINES:
- Focus on customer problems and questions
- Be specific and actionable
- Avoid being overly salesy
- Vary complexity (beginner to advanced)
- Cover full customer journey
- Use natural, conversational language
- Make titles click-worthy but not clickbait
- Include both evergreen and timely topics

FORMAT YOUR RESPONSE AS JSON ARRAY:
[
  {{
    "title": "5 Signs Your AC Needs Immediate Repair",
    "category": "problem-solving",
    "hook": "Is your AC making strange noises? Don't ignore these warning signs.",
    "keywords": ["AC repair", "air conditioning problems", "HVAC troubleshooting"],
    "priority": "high",
    "target_audience": "homeowners with older AC systems",
    "description": "Identify common AC problems before they become expensive emergencies.",
    "funnel_stage": "awareness"
  }}
]

Generate all {count} topics now, ensuring variety and value for the business and audience:"""

        return prompt

    def _parse_topics(self, content: str, industry: str, brand_info: Dict) -> List[TopicIdea]:
        """Parse Claude's response into TopicIdea objects"""

        try:
            # Try to extract JSON from the response
            # Claude might wrap it in markdown code blocks
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            topics_data = json.loads(content.strip())

            topics = []
            for data in topics_data:
                # Handle keywords as string or list
                keywords = data.get('keywords', [])
                if isinstance(keywords, str):
                    keywords = [k.strip() for k in keywords.split(',')]

                topic = TopicIdea(
                    title=data.get('title', 'Untitled'),
                    category=data.get('category', 'educational').lower(),
                    hook=data.get('hook', ''),
                    keywords=keywords,
                    priority=data.get('priority', 'medium').lower(),
                    target_audience=data.get('target_audience', brand_info.get('target_audience', '')),
                    description=data.get('description', ''),
                    funnel_stage=data.get('funnel_stage', 'awareness').lower()
                )
                topics.append(topic)

            return topics

        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse topics from Claude response: {str(e)}\nContent: {content[:500]}")

    def generate_topic_batch(
        self,
        industry: str,
        services: List[str],
        brand_info: Dict,
        category: str,
        count: int = 20
    ) -> List[TopicIdea]:
        """
        Generate topics for a specific category.

        Args:
            industry: Industry type
            services: Services offered
            brand_info: Brand information
            category: Specific category to focus on
            count: Number of topics to generate

        Returns:
            List of TopicIdea objects for the specified category
        """

        category_descriptions = {
            'educational': 'Educational content that explains concepts and builds trust',
            'how-to': 'Step-by-step guides and instructional content',
            'problem-solving': 'Solutions to specific customer pain points and issues',
            'seasonal': 'Timely content relevant to current season, weather, or holidays',
            'promotional': 'Content showcasing services, differentiators, and offers'
        }

        category_desc = category_descriptions.get(category, category)

        prompt = f"""You are an expert content strategist for {industry} businesses.

Generate {count} video topic ideas specifically for the "{category}" category.

CATEGORY FOCUS: {category_desc}

BUSINESS INFORMATION:
- Business Name: {brand_info.get('business_name', 'the business')}
- Industry: {industry}
- Services: {', '.join(services)}
- Target Audience: {brand_info.get('target_audience', 'homeowners')}

Generate {count} unique "{category}" video topics in JSON format:
[
  {{
    "title": "Video title here",
    "category": "{category}",
    "hook": "Compelling opening line",
    "keywords": ["keyword1", "keyword2", "keyword3"],
    "priority": "high|medium|low",
    "target_audience": "specific audience segment",
    "description": "Brief description",
    "funnel_stage": "awareness|consideration|decision|retention"
  }}
]

Make each topic unique, valuable, and specifically tailored to the {category} category:"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                temperature=1.0,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text
            topics = self._parse_topics(content, industry, brand_info)

            return topics[:count]

        except Exception as e:
            raise Exception(f"Error generating {category} topics: {str(e)}")

    def refine_topic(self, topic: TopicIdea, refinement_request: str) -> TopicIdea:
        """
        Refine a single topic based on feedback.

        Args:
            topic: Original topic to refine
            refinement_request: What to change or improve

        Returns:
            Refined TopicIdea
        """

        prompt = f"""You are a content strategist. Refine this video topic based on the request:

ORIGINAL TOPIC:
Title: {topic.title}
Category: {topic.category}
Hook: {topic.hook}
Keywords: {', '.join(topic.keywords)}
Description: {topic.description}

REFINEMENT REQUEST:
{refinement_request}

Provide the refined topic in JSON format:
{{
  "title": "refined title",
  "category": "{topic.category}",
  "hook": "refined hook",
  "keywords": ["keyword1", "keyword2"],
  "priority": "{topic.priority}",
  "target_audience": "{topic.target_audience}",
  "description": "refined description",
  "funnel_stage": "{topic.funnel_stage}"
}}"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.content[0].text
            refined_topics = self._parse_topics(content, "", {})

            return refined_topics[0] if refined_topics else topic

        except Exception as e:
            print(f"Warning: Failed to refine topic: {str(e)}")
            return topic


def main():
    """Example usage"""

    # Example configuration
    brand_info = {
        "business_name": "ABC Heating & Cooling",
        "positioning": "family-owned, 20+ years experience, same-day service",
        "target_audience": "homeowners 30-65 years old",
        "location": "Raleigh, NC"
    }

    services = [
        "AC repair",
        "heating installation",
        "HVAC maintenance",
        "duct cleaning",
        "thermostat upgrades"
    ]

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY not set. Set it to test topic generation.")
        print("Example: export ANTHROPIC_API_KEY='your-key-here'")
        return

    try:
        generator = TopicGenerator()

        print("Generating 10 sample topics for ABC Heating & Cooling...\n")

        topics = generator.generate_topics(
            industry="hvac",
            services=services,
            brand_info=brand_info,
            count=10
        )

        for i, topic in enumerate(topics, 1):
            print(f"{i}. {topic.title}")
            print(f"   Category: {topic.category} | Priority: {topic.priority}")
            print(f"   Hook: {topic.hook}")
            print(f"   Keywords: {', '.join(topic.keywords)}")
            print(f"   Audience: {topic.target_audience}\n")

    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
