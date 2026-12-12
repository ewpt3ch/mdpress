mdpress ![Deploy status](https://github.com/ewpt3ch/mdpress/actions/workflows/deploy.yml/badge.svg)

Deployment example: [Dixie Flatline Resume](https://ewpt3ch.github.io/mdpress)

# mdpress markdown publishing pipeline

A markdown to HTML/PDF publishing pipeline. Write content as modular markdown sections, configure document assembly in 'config.yaml' along with 'author' and get styled HTML plus pretty and ats friendly PDFs with github actions on push.

## Origin

This project originated as pipeline for my personal resume. I chose to spin this off as a separate project with fictional example content and a fresh commit history, replacing all personal information with fictional example content: a resume for Dixie Flatline, a character from William Gibson's *Neuromance*. Sample content is fictional: no affiliation with or endorsement by the author.

### TODO

- implement config file
- DRY main.py
- create an actions workflow that publishes using github pages
- ~rewrite README to reflect name change~
- ~create a generic sample for publishing~
- ~change build status badge for github~

### How it works
Source materials are written in [markdown](https://www.markdownguide.org/) and stored in the markdown/ folder. The source files can be monolithic or modular. When the project is pushed and has changes:
- in the markdown folder
- the src folder
- github actions path
- manually via github actions ui
html and pdf outputs are generated and published to githubpages based on the source modules configured in config.yaml.

### How to use it yourself
- clone the repo
- copy config.yaml.example to config.yaml, edit to match your project.
- replace the content in markdown folder with your own
- edit github actions to build and publish to your github page.
- content could be a blog, resume(my use case), notes, anything text based.
