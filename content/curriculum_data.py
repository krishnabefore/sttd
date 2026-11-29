"""Aggregated subjects, topics, theory articles, and quiz data for seeding."""
from content.articles_dsa_part1 import TOPICS_DSA_PART1
from content.articles_dsa_part2 import TOPICS_DSA_PART2
from content.articles_web_ml import TOPICS_WEB_ML

SUBJECTS = [
    {
        'slug': 'dsa',
        'name': 'Data Structures & Algorithms',
        'description': 'Core problem-solving patterns from complexity basics and arrays through trees, graphs, and dynamic programming.',
        'sort_order': 1,
    },
    {
        'slug': 'web-development',
        'name': 'Web Development',
        'description': 'HTML/CSS layout & parsing, JavaScript closures & async patterns, and backend HTTP/REST/caching fundamentals.',
        'sort_order': 2,
    },
    {
        'slug': 'machine-learning',
        'name': 'Machine Learning',
        'description': 'Data preprocessing & scaling, regression/classification metrics, and neural network optimization.',
        'sort_order': 3,
    },
]

TOPICS = TOPICS_DSA_PART1 + TOPICS_DSA_PART2 + TOPICS_WEB_ML
