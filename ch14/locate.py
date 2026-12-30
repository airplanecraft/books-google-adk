"""Locate the installed ADK tool trajectory evaluator for optional reading.
Book: Chapter 14, section 14.4
Run: python ch14/locate.py
"""
from inspect import getfile

from google.adk.evaluation import trajectory_evaluator

print(getfile(trajectory_evaluator))
