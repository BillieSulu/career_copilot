
# Gemini Error Handling

## Overview

CareerAI Copilot uses Google's Gemini API to analyze
job descriptions and extract structured information.

The application implements error handling to improve
reliability and provide meaningful feedback.

## 1. Request Timeout

GEMINI_TIMEOUT controls how long the application waits
for a Gemini response.

## 2. Response Validation

The application checks for empty responses and validates
structured JSON output.

## 3. JSON Parsing

The application first uses Gemini's parsed response.
If unavailable, it attempts to parse the raw JSON text.

## 4. Custom Exceptions

LLMServiceError handles AI-related failures.

DatabaseServiceError handles database-related failures.

## 5. FastAPI Error Handling

Custom exceptions are converted into structured HTTP
responses containing an error category and message.

## 6. Frontend Error Handling

React uses fetch to communicate with FastAPI.

The frontend displays backend error messages and provides
a manual retry option.

## 7. Testing

Pytest is used for unit and integration testing.
Gemini requests are mocked during unit tests.
