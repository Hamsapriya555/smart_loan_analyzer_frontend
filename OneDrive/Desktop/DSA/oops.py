'''Design a class DiaryEntry to represent a personal diary note.
 Each entry should have: date, title, and content.
 Provide methods to:
  • Display the full diary entry in a neat format (date, title, content).
  • Count and return the number of words in the content.
 Create at least 2 entries and demonstrate usage of the methods.'''

class dairyentry:
    def __init__(self,date,title,content):
        self.date=date
        self.title=title
        self.content=content

    def __str__(self):
        return f"{self.date},{self.title},{self.content}"
    
    def count(self):
        return (len(self.content.split()))

d1=dairyentry('12-01-2027',"fuck","i am fucking rich")
print(d1)
print("word count",d1.count())



'''Build a class Calculator that performs basic arithmetic.
 Constructor should accept two numbers.
 Provide methods for:
  • Addition
  • Subtraction
  • Multiplication
  • Division (handle division by zero gracefully).
 Demonstrate operations with different inputs.'''

class Calculator:
    def __init__(self,a,b):
        self.a=a
        self.b=b
    def add(self):
        return self.a+self.b
    def sub(self):
        return self.a-self.b
    def mul(self):
        return self.a*self.b
    def div(self):
        if self.b>0:
            return self.a/self.b
calc1=Calculator(2,4)
print(calc1.add())
print(calc1.sub())
print(calc1.mul())
print(calc1.div())


'''Develop a class Temperature to store temperature in Celsius.
 Store Celsius value as an attribute.
 Provide methods to:
  • Convert Celsius to Fahrenheit.
  • Convert Celsius to Kelvin.
 Demonstrate conversions for at least 3 different values.'''

class Temperature:
    def __init__(self,cel):
        self.cel=cel
    def cel_To_fah(self):
        return f"{self.cel} in fahrenheit is {int((9/5)*self.cel+32)}"
    def cel_kelvin(self):
        return f"{self.cel} in kelvin is {self.cel + 273.15}"
    
temp1=Temperature(27)
print(temp1.cel_kelvin())
print(temp1.cel_To_fah())

'''Create a class Track to model a music track.
 Attributes: title, artist, duration (in seconds).
 Methods:
  • Display track details in a userfriendly format.
  • Check if the track is longer than 5 minutes.
 Demonstrate with 2–3 tracks.'''

class Track:
    def __init__(self,title,artist,duartion):
        self.title=title
        self.artist=artist
        self.duration=duartion

    def __str__(self):
        return f"{self.title}is sung by {self.artist} and i has {self.duration} duration"
    def check_dur(self):
        if self.duration/60>5:
            return f"{self.title} has more than 5 min duration"
        
track1=Track("O kencha","darshan",700)
print(track1.check_dur())

         
'''Model a gym membership system using a class Member.
 Attributes: name, membership_type ('monthly' or 'annual'), fee.
 Methods:
  • Display member details.
  • Calculate and return total payable fee based on type:
     Monthly → fee × 12
     Annual → fee (single payment)
 Demonstrate with both membership types.'''

class Member:
    def __init__(self,name, membership_type, fee):
        self.name=name
        self.membership_type=membership_type
        self.fee=fee
    def __str__(self):
        return f"{self.name} has {self.membership_type} membership type"
    def tot_pay(self):
        if self.membership_type == 'monthly'.lower():
            return f"ur fee is {self.fee*12}"
        else:
            return f"urs is single payment "
mem1=Member("hamsa",'monthly',200)
mem2=Member("shiva","year",12000)
print(mem1.tot_pay())
print(mem2.tot_pay())

        


    

    
