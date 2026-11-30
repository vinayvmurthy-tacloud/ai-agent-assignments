---
name: csv-null-and-duplicate-audit
description: Use when the user asks to check a CSV or data table for blank values, missing fields, or duplicate rows/IDs, or wants a quick data cleanliness check without naming a command.
---

# CSV Null and Duplicate Audit

## Step 1: Identify Target and Key Column
Look at the CSV file mentioned by the user and identify the ID/key column and all columns.

## Step 2: Check Missing Values
Count blank or null values in every column and list the affected row numbers.

## Step 3: Check Duplicate IDs
Find repeated values in the primary ID column and report which rows duplicate them.

## Step 4: Present Summary
Show a clean bullet list of findings and whether the file passes or fails.