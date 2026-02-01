from fastapi import FastAPI, HTTPException, HTTPException
from enum import IntEnum
from typing import List, Optional
from pydantic import BaseModel, Field


app = FastAPI()


class PriorityLevel(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class TodoBase(BaseModel):
    title: str = Field(..., example="Title", min_length=3, max_length=50)
    description: str = Field(..., example="Description", max_length=200)
    priority: PriorityLevel = Field(
        default=PriorityLevel.LOW, example=PriorityLevel.MEDIUM)
    completed: bool = Field(default=False, example=False)


class TodoCreate(TodoBase):
    pass


class TodoUpdate(TodoBase):
    title: Optional[str] = Field(None, example="Title",
                                 min_length=3, max_length=50)
    description: Optional[str] = Field(
        None, example="Description", max_length=200)
    priority: Optional[PriorityLevel] = Field(
        None, example=PriorityLevel.MEDIUM)
    completed: Optional[bool] = Field(None, example=False)


class TodoItem(TodoBase):
    id: int = Field(..., example=1,
                    description="The unique identifier of the todo item")


todo_list = [
    TodoItem(id=1, title="Buy groceries",
             description="Buy milk, eggs, and bread", completed=False, priority=PriorityLevel.MEDIUM),
    TodoItem(id=2, title="Walk the dog",
             description="Take the dog for a 30-minute walk", completed=False, priority=PriorityLevel.HIGH),
]


@app.get("/", response_model=List[TodoItem])
def get_todo_list(first_n: int = None):
    if first_n:
        return todo_list[:first_n]
    else:
        return todo_list


@app.get('/todos/{id}', response_model=TodoItem)
def get_todo_item(id: int):
    for todo in todo_list:
        if todo.id == id:
            return todo

    raise HTTPException(status_code=404, detail="Todo item not found")


@app.post("/todos/", response_model=TodoItem)
def add_todo_item(todo_data: TodoCreate):
    new_id = max(todo.id for todo in todo_list) + 1 if todo_list else 1
    new_todo = TodoItem(id=new_id, title=todo_data.title,
                        description=todo_data.description, completed=False, priority=todo_data.priority)
    todo_list.append(new_todo)
    return new_todo


@app.put("/todos/{id}", response_model=TodoItem)
def update_todo_item(id: int, todo_data: TodoUpdate):
    for todo in todo_list:
        if todo.id == id:
            todo.title = todo_data.title
            todo.description = todo_data.description
            todo.priority = todo_data.priority
            todo.completed = todo_data.completed
            return todo


@app.delete("/todos/{id}", response_model=TodoItem)
def delete_todo_item(id: int):
    for index, todo in enumerate(todo_list):
        if todo.id == id:
            deleted_todo = todo_list.pop(index)
            return deleted_todo

    raise HTTPException(status_code=404, detail="Todo item not found")
