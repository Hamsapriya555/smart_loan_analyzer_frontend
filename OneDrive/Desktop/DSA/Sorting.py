# INSERTION SORT(TIME COMPLEXITY BEST--O(N), WORST--O(N*N))
#(SPACE COMPLEXITY -- O(N))

#It’s like sorting playing cards in your hand — you take the next card and place it where it belongs.
def sort_list(unsorted_list: list[int]) -> list[int]:
    for i in range(1,len(unsorted_list)):
        key=unsorted_list[i]
        j=i-1
        while j >= 0 and unsorted_list[j] > key:
            unsorted_list[j + 1] = unsorted_list[j]
            j -= 1
        unsorted_list[j + 1] = key
    return unsorted_list

if __name__ == "__main__":
    unsorted_list = [int(x) for x in input().split()]
    res = sort_list(unsorted_list)
    print(" ".join(map(str, res)))




# SELECTION SORT
'''Concept: Selection sort repeatedly finds the minimum element from the unsorted part and swaps it with the first element of the unsorted part, growing the sorted section step by step.

Time Complexity:

Best case → O(n²)

Average case → O(n²)

Worst case → O(n²)

Space Complexity: O(1) (in-place, no extra memory needed).'''

def sort_list(unsorted_list: list[int]) -> list[int]:
    n= len(unsorted_list)
    for i in range(n-1):
        min_index=i
        for j in range(i+1,n):
            if unsorted_list[j]<unsorted_list[min_index]:
                min_index=j
# swappingg
        unsorted_list[i],unsorted_list[min_index]=unsorted_list[min_index],unsorted_list[i]
    return unsorted_list

if __name__=="__main__":
    arr = [int(x) for x in input("Enter numbers: ").split()]
    print("Original:", arr)
    sorted_arr = sort_list(arr)
    print("Sorted:", sorted_arr)


#bubble sort
'''🔹 Algorithm (Step by Step)

Suppose we have an array: [5, 3, 8, 4, 2]

Compare the first two elements:

If arr[j] > arr[j+1], swap them.

[5, 3, 8, 4, 2] → [3, 5, 8, 4, 2]

Move to next pair: compare 5 and 8 (no swap).

[3, 5, 8, 4, 2]

Compare 8 and 4, swap.

[3, 5, 4, 8, 2]

Compare 8 and 2, swap.

[3, 5, 4, 2, 8]

👉 After the first pass, the largest element (8) is at the correct position.
We repeat this process for the remaining elements.'''

def sort_list(unsorted_list: list[int]) -> list[int]:
    n= len(unsorted_list)
    for i in range(n-1):
        for j in range(n-i-1):
            if unsorted_list[j]>unsorted_list[j+1]:
                unsorted_list[j],unsorted_list[j+1]=unsorted_list[j+1],unsorted_list[j]
    return unsorted_list

if __name__=="__main__":
    arr = [int(x) for x in input("Enter numbers: ").split()]
    print("Original:", arr)
    sorted_arr = sort_list(arr)
    print("Sorted:", sorted_arr)



# Merge sort

