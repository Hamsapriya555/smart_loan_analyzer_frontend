'''Lab 1 — Favorite Fruits (lists + iteration)
Problem
Create a list of 5 fruits. Write a function `print_fruits(fruits)` that iterates and prints each fruit with numbering starting at 1.
Example Input
fruits = ["Apple", "Banana", "Mango", "Orange", "Grapes"]
Call: print_fruits(fruits)
Expected Output
1. Apple
2. Banana
3. Mango
4. Orange
5. Grapes'''

lst=["Apple", "Banana", "Mango", "Orange", "Grapes"]
def fav_fr(lst):
    for i, fruit in enumerate(lst, start=1):
        print(f"{i}.",fruit)
fav_fr(lst)


'''Lab 2 — Fruit Colors (dictionary access)
Problem 
Create a dictionary mapping fruit → color. Write `get_color(fruit_colors, fruit)` to return the color for a given fruit name.
Example Input 
fruit_colors = {"Apple":"Red","Banana":"Yellow","Grapes":"Green"}
Call: get_color(fruit_colors, "Apple")
Expected Output 
Red'''

dic={'apple':'red','orange':'orange','mango':'green'}
def get_colo(dic,key):
    return dic[key]
print(get_colo(dic,'apple'))


'''Lab 3 — Add a Fruit (list methods + dict methods)
Problem 
Write `add_fruit(fruits, fruit_colors, fruit, color)` that:
1. appends the fruit to the list, 2) adds fruit:color to the dictionary, and 3) returns both updated structures.
Example Input 
Start: fruits = ["Apple","Banana"]
Start: fruit_colors = {"Apple":"Red","Banana":"Yellow"}
Call: add_fruit(fruits, fruit_colors, "Mango", "Yellow")
Expected Output 
Updated list: ["Apple","Banana","Mango"]
Updated dict: {"Apple":"Red","Banana":"Yellow","Mango":"Yellow"}'''

fruits=["Apple","Banana"]
fruit_colors = {"Apple":"Red","Banana":"Yellow"}
def add_fru(fruit_colors,key,value):
    fruits.append(key)
    fruit_colors[key]=value
    return fruits,fruit_colors
print(add_fru(fruit_colors,'mango','green'))

'''Lab 4 — Remove a Fruit (remove from both)
Problem 
Write `remove_fruit(fruits, fruit_colors, fruit)` that removes the fruit from the list and deletes its key from the dictionary.
Example Input 
Start: fruits = ["Apple","Banana","Mango"]
Start: fruit_colors = {"Apple":"Red","Banana":"Yellow","Mango":"Yellow"}
Call: remove_fruit(fruits, fruit_colors, "Banana")
Expected Output 
Updated list: ["Apple","Mango"]
Updated dict: {"Apple":"Red","Mango":"Yellow"}'''

fruits = ["Apple","Banana","Mango"]
fruit_colors = {"Apple":"Red","Banana":"Yellow","Mango":"Yellow"}

def rem_fr(fruit_colors,key):
    fruits.remove(key)
    del fruit_colors[key]
    return fruit_colors,fruits
print(rem_fr(fruit_colors,'Mango'))


'''Lab 5 — Find Fruits by Color (iteration over dict)
Problem 
Write `find_fruits_by_color(fruit_colors, color)` that returns a list of fruit names with the requested color.
Example Input 
fruit_colors = {"Apple":"Red","Banana":"Yellow","Mango":"Yellow","Grapes":"Green"}
Call: find_fruits_by_color(fruit_colors, "Yellow")
Expected Output 
["Banana","Mango"]'''

fruits = ["Apple","Banana","Mango"]
fruit_colors = {"Apple":"Red","Banana":"Yellow","Mango":"Yellow"}
def find_colors(fruit_colors,color):
    result=[]
    for fruit,clr in fruit_colors.items():
        if clr==color:
            result.append(fruit)
    return result
      
print(find_colors(fruit_colors,'Yellow'))

'''Lab 1 — Student Records (list of dicts + iteration)
Problem 
Create a list of student dictionaries: { "name": str, "grades": [ints] }. Write `print_students(students)` to print each student’s name and grade list.
Example Input 
students = [{"name":"Alice","grades":[82,91]}, {"name":"Bob","grades":[70,75]}, {"name":"Cara","grades":[90,95]}]
Call: print_students(students)
Expected Output 
Alice: [82, 91]
Bob: [70, 75]
Cara: [90, 95]'''

students = [{"name":"Alice","grades":[82,91]}, {"name":"Bob","grades":[70,75]}, {"name":"Cara","grades":[90,95]}]
def pri_stu(students):
    for stu in students:
        print(f"{stu['name']}: {stu['grades']}")
pri_stu(students)


students = [{"name":"Alice","grades":[82,91]}, {"name":"Bob","grades":[70,75]}, {"name":"Cara","grades":[90,95]}]
def add_gr(students,names,grad):
    for stu in students:
        if names==stu['name']:
            stu['grades'].append(grad)
            return students
print(add_gr(students,'Alice','99'))



'''Lab 3 — Recent Grades (slicing)
Problem 
Write `recent_grades(students, name, n)` that returns the last `n` grades for the named student using list slicing.
 Example Input 
Using updated students
Call: recent_grades(students, "Alice", 2)
Expected Output 
[91, 88]'''

students = [{"name":"Alice","grades":[82,91]}, {"name":"Bob","grades":[70,75]}, {"name":"Cara","grades":[90,95]}]
def rec_gra(students,nam,val):
    for stu in students:
        if nam==stu['name']:
            return stu['grades'][:val]
print(rec_gra( students,'Bob',2))

'''Lab 4 — Student Average + Global Class Total (scope)
Problem 
Maintain a global variable class_total initialized to 0.
Write `average_grade(students, name)` that:
1. computes the student’s average, 2) adds that average into class_total, and 3) returns the student’s average.
Example Input 
class_total = 0 (global)
Call: average_grade(students, "Bob") then check class_total
Expected Output 
Bob's average: 72.5
class_total after call: 72.5'''

class_to=0
students = [{"name":"Alice","grades":[82,91]}, {"name":"Bob","grades":[70,75]}, {"name":"Cara","grades":[90,95]}]
def get_av(students,namee):
    for stu in students:
        if namee==stu['name']:
            stu_avg=sum(stu['grades'])/len(stu['grades'])
            global class_to
            class_to+=stu_avg
    return stu_avg,class_to
print(get_av(students,'Bob'))



'''Lab 5 — Class Ranking (lambda + sorted)
Problem 
Write `rank_students(students)` that ranks students descending by average grade using sorted(..., key=lambda ...) and returns a list of names in rank order.
Example Input 
Use current students
Call: rank_students(students)
Expected Output 
["Cara","Alice","Bob"]'''

students = [
    {"name": "Alice", "grades": [82, 91]},
    {"name": "Bob",   "grades": [70, 75]},
    {"name": "Cara",  "grades": [90, 95]}
]

def rank(students):
    # Use sorted() so it returns a new list
    ranked = sorted(students, key=lambda b: sum(b['grades']) / len(b['grades']), reverse=True)
    # Extract only names
    return [s['name'] for s in ranked]

print(rank(students))






'''Lab 1 — Library Catalog (nested dict values)
Problem 
Create a dictionary library where each key is a book title and each value is a dict: {"author": str, "genres": [str], "copies": int}.
Write `add_book(library, title, author, genres, copies)` to insert or update a book.
Example Input 
Start: library = {}
Call: add_book(library, "Clean Code", "Robert C. Martin", ["Programming"], 4)
Expected Output 
{"Clean Code":{"author":"Robert C. Martin","genres":["Programming"],"copies":4}}'''

lib={"title":{"author": str, "genres": [str], "copies": int}}

def add_book(lib, title, author, genres, copies):
    lib['title']=title
    lib['author']=author
    lib['genres']=genres
    lib['copies']=copies
    return lib
print(add_book(lib,"Clean Code","Robert C. Martin",["Programming"],4))

'''Lab 2 — Borrow Book (dict mutation + checks)
Problem 
Write `borrow_book(library, title)` that decreases copies by 1 only if a copy is available; otherwise return the message "Not available".
Example Input 
Library contains: "Clean Code": copies 4
Call: borrow_book(library, "Clean Code")
Expected Output 
Updated copies for "Clean Code": 3'''

lib={"Clean Code":{"author":"Robert C. Martin","genres":["Programming"],"copies":4}}
def borrow_book(lib,title):
    if title in lib:
        if lib[title]['copies']>0:
            lib[title]['copies']-=1
            return f"{title} borrowed. left copies are{lib[title]['copies']}"
        else:
            return 'No Books Available'
    else:
        return 'Not Available'
print(borrow_book(lib,"Clean Code"))


'''Lab 3 — Search Catalog (lambda sort)
Problem 
Write `search_books(library, keyword)` that returns a list of titles where the keyword appears in the title or author (case-insensitive). Sort the results alphabetically using a lambda as the key.
Example Input 
Library contains: "Clean Code" by Robert C. Martin, "Code Complete" by Steve McConnell, "Deep Work" by Cal Newport
Call: search_books(library, "code")
Expected Output 
["Clean Code","Code Complete"]'''






'''Lab 4 — Borrowed Books by Student (lists + dicts integration)
Problem 
Extend each student dictionary with "borrowed_books": [str].
Write `borrow_for_student(students, name, library, title)` that:
1. adds the book title to the student’s borrowed_books list, and
2. decreases the copies count in library.
Example Input 
Student: {"name":"Alice","grades":[82,91,88],"borrowed_books":[]}
Library: "Clean Code": copies 3
Call: borrow_for_student(students, "Alice", library, "Clean Code")
Expected Output 
Alice.borrowed_books → ["Clean Code"]
Library["Clean Code"].copies → 2

Lab 5 — Most Prolific Author (iterate dicts + aggregate)
Problem 
Write `popular_author(library)` that iterates the catalog and returns the author who has the highest total number of copies across all their titles (sum of copies per author).
Example Input 
Library contains:
  "Clean Code" (Robert C. Martin, copies 2)
  "Clean Coder" (Robert C. Martin, copies 1)
  "Deep Work" (Cal Newport, copies 3)
Call: popular_author(library)
Expected Output 
"Robert C. Martin"  (total copies = 3)'''






    

