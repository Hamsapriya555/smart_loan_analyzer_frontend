# This code checks if a number is an Armstrong number
# An Armstrong number is a number that is equal to the sum of its own digits each raised to the power of the number of digits.
# For example, 153 is an Armstrong number because 1^3 + 5^3 + 3^3 = 153.

n=input("Enter a num:")
def armstrong (n):
    total=0
    for i in n:
        total += int(i)**len(n)
    return total==int(n)

print(armstrong(n))



#Leap year check
# A leap year is a year that is divisible by 4, but not divisible by 100, unless it is also divisible by 400.
# This means that the year 2000 was a leap year, but the year 1900 was not.

year = int(input("enter year:"))
if (year%100!=0 and year%4==0 or year%400==0):
    print("it is leap year")


#swap 3 numbers without using a temporary variable

a=10
b=20
c=30

a=a+b+c
b=a-(b+c)
c=a-(b+c)
a=a-(b+c)
print(a,b,c)



#prime or not

n=int(input("enter a number:"))
def isprime(n):
        if n<=1:
            return False
        elif n==2:
            return True
        else:
            for i in range(2,int(n**0.5)+1):
                if n%i==0:
                    return False
            return True
print(isprime(n))


# decimal to binary,octal,hexadecimal

n=int(input("enter a num"))

def decimal_to_bin(n):
    bin=""

    while n>0:
        bin=str(n%2)+bin #for octal use 8 and for hexadecimal use 16
        n=n//2
    return bin
print("binary:",decimal_to_bin(n))






# second largest and second smallest in array

arr=[2,1,4,23,100]
lar=float('-inf')
sec_lar=float('-inf')

for i in range(len(arr)):
    if arr[i]>lar:
        sec_lar=lar
        lar=arr[i]
    elif arr[i]>sec_lar and arr[i]!=lar:
        sec_lar=arr[i]
print("second largest is:",sec_lar)
print("largest is:",lar)

# second smallest in array

arr=[2,1,4,23,100]
small=float('inf')
sec_small=float('inf')

for i in range(len(arr)):
    if arr[i]<small:
        sec_small=small
        small=arr[i]
    elif arr[i]<sec_small and arr[i]!=small:
        sec_small=arr[i]
print("second smallest is:",sec_small)
print("smallest is:",small)
        
#Remove duplicates without using set(consecutive duplicates)
1,2,3,3,3,4,5,5
arr=list(input("enter numbers:"))
updated_arr=[]
def remove_dup(arr):
    for i in range(len(arr)):
        if arr[i]==arr[i+1]:
            continue
        else:
            updated_arr.append(arr[i])
    return updated_arr

print("array withou duplicates:",remove_dup(arr))


#Remove duplicates without using set(non-consecutive duplicates)
#1,2,3,3,3,4,5,5,2

arr=list(input("enter numbers:"))
updated_arr=[]
def rem_dup(arr):
    for i in arr:
        if i not in updated_arr:
            updated_arr.append(i)
    return updated_arr

print(rem_dup(arr))


# in cpp

'''include <iostream>
include <unordered_set>
include <vector>
using namespace std;

int main() {
    string arr = "323121";
    unordered_set<char> seen;
    vector<char> result;

    for (char c : arr) {
        if (seen.find(c) == seen.end()) {
            result.push_back(c);
            seen.insert(c);
        }
    }

    cout << "Array without duplicates: ";
    for (char c : result) cout << c << " ";
}'''


# Palindrome check for list

def check_palindrome(lst):
    left =0
    right=len(lst)-1
    while left<right:
        if lst[left]!=lst[right]:
            return False
        
        left+=1
        right-=1
    return True
list1=[1,2,2,1]
print(check_palindrome(list1))


    
   


#palindrome with slicing numbers

def palin(arr):
    return str(arr)==str(arr)[::-1]
print(palin(1221))


# palindrom check for numbers with reversing
def check_number_palindrome(n):
    original = n
    rev = 0
    while n > 0:
        digit = n % 10
        rev = rev * 10 + digit
        n //= 10
    return original == rev

print(check_number_palindrome(1221))  # True




# Rock Paper Scissor

pl1=int(input("pl1 enter:"))
pl2=int(input("pl2 enter:"))
def ro_pa_sc(pl1,pl2):
    if pl1==1 and pl2==2 or pl1 == 2 and pl2==3 or pl1==3 and pl2==1:
        return "pl2 won"
    elif pl1 == 2 and pl2 == 1 or pl1==3 and pl2==2 or pl1==1 and pl2==3:
        return "pl1 won"
  
print(ro_pa_sc(pl1,pl2))

# ATM SIMULATOR
#ATM Simulator: User enters PIN, checks balance, withdraws/deposits money. Handle invalid PIN and insufficient balance
balance=0



def check_balance():
    atm_pin=input("Enter you atm pin")
    if not atm_pin.isdigit() or len(atm_pin)!=4:
     
     return "INVALID PIN"
    return f"your balance:{balance}"

def withdraw():
    global balance
    atm_pin=input("Enter you atm pin")
    if not atm_pin.isdigit() or len(atm_pin)!=4:
     return "INVALID PIN"
    amount=int(input("enter amount u want to withdraw:"))
    if balance>=amount:
        balance-=amount
        return f"WITHDRAW SUCCESSFUL . ur balance is {balance}"
    else:
        return "INSUFFICIENT BALANCE"
    
def deposit():
    global balance
    atm_pin=input("Enter you atm pin")
    if not atm_pin.isdigit() or len(atm_pin)!=4:
     
     return "INVALID PIN"
    amount=int(input("enter amount u want to deposit:"))
    balance+=amount
    return f"DEPOSITED SUCCESSFUL . ur balance is {balance}"
while True:
    user_input=input("How can I help you").lower()
    if user_input=="check balance":
        print(check_balance())
    elif user_input=="withdraw":
        print(withdraw())
    elif user_input=="deposit":
        print(deposit())
    else:
        print("INVALID INPUT")


# LIBRARY MANAGEMENT SYSTEM
#Library Book Borrowing System: Store available books, let user borrow/return, track borrowed books.

available_books = ["Book A", "Book B", "Book C"]
borrowed_books = []
def display_books():
    print("Available Books:")
    for book in available_books:
        print(book) 

def borrow_book(book_name):
    if book_name in available_books:
        available_books.remove(book_name)
        borrowed_books.append(book_name)
        return f"You have borrowed {book_name}"
    else:
        return "Book not available" 
    
def return_book(book_name):
    if book_name in borrowed_books:
        borrowed_books.remove(book_name)
        available_books.append(book_name)
        return f"You have returned {book_name}"
    else:
        return "You did not borrow this book"
while True:
    user_input = input("Enter command (display, borrow <book>, return <book>, exit): ").lower()
    if user_input == "display":
        display_books()
    elif user_input.startswith("borrow "):
        book_name = user_input.split(" ", 1)[1]
        print(borrow_book(book_name))
    elif user_input.startswith("return "):
        book_name = user_input.split(" ", 1)[1]
        print(return_book(book_name))
    elif user_input == "exit":
        break
    else:
        print("Invalid command")



# GUESS THE NUMBER
import random
sec_num = random.randint(1,100)
def guess_num():
    while True:
        user_in=int(input("guess the num"))
        if user_in < sec_num:
            print("ur value is lower")
        elif user_in >sec_num:
            print("ur value is higher")
        else:
            print( "u gottcha")
            break
guess_num()




#Create a Contact Book program → Add, search, and delete contacts using lists and conditionals.

contacts=[sunitha,vanitha,banitha]

def add_cont(cont):
    if cont not in contacts:
        contacts.append(cont)
    




#LOOPS BASIC QUESTIONS


'''Write a program that prints all natural numbers from 1 to 20 using a while loop.
Loop type: while
Start: 1
End: 20
Output: Sequence of numbers'''



i=1
while i<=20:
    print(i)
    i+=1


'''Write a program that displays all even numbers between 1 and 50 using a for loop and range().
Loop type: for with range(start, stop, step)
Range: 1–50
Condition: Only even numbers
Output: Even number sequence'''


for i in range(2,51,2):
    print(i)
    
'''write a program that prints the multiplication table of 7 from 1 × 7 up to 10 × 7.
Loop type: for
Multiplicand: 7
Range: 1–10
Output: Multiplication results'''

for i in range(1,11):
    print(f"7 X {i}=",7*i)


'''Write a program to calculate and display the sum of the first 100 natural numbers.
Loop type: for or while
Range: 1–100
Operation: Summation
Output: Single number (sum)'''
sum=0
for i in range(1,101):
    sum+=i
print("sum is :",sum)


'''Write a program that prints numbers in reverse order starting from 10 down to 1 using a while loop.
Loop type: while
Start: 10
End: 1
Operation: Decrement
Output: Countdown sequence'''
i=10
while i>=0:
    print(i)
    i=i-1


















#Write a program to simulate a simple Tic-Tac-Toe game (Player vs Player).








        


