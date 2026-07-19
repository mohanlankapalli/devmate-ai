# API Specification

## POST /chat

Purpose

Send a question to AI.

Request

{
    "message":"string"
}

Response

{
    "answer":"string"
}

---

## GET /history

Purpose

Retrieve previous chats.

Response

[
  {
    "question":"",
    "answer":"",
    "createdAt":""
  }
]