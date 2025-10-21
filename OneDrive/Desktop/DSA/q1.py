'''Problem Statement
You are given a list of time slots, where each time slot is represented as a pair [begin, finish]. Your task is to combine all time slots that overlap or touch each other, and return a list of the combined, non-overlapping time slots that include all the original ones.
 
Example 1:
Input: time_slots = [[1,3],[2,6],[8,10],[15,18]] Output: [[1,6],[8,10],[15,18]] Explanation: Time slots [1,3] and [2,6] overlap, so combine them into [1,6].
 
Example 2:
Input: time_slots = [[1,4],[4,5]] Output: [[1,5]] Explanation: Time slots [1,4] and [4,5] touch at 4, so they are considered overlapping and combined.
 
Example 3:
Input: time_slots = [[4,7],[1,4]] Output: [[1,7]] Explanation: Time slots [1,4] and [4,7] touch, so combine into [1,7].
 
Constraints:
1 <= time_slots.length <= 10^4
time_slots[i].length == 2
0 <= begin_i <= finish_i <= 10^4'''

class Solution:
    def merge(self, time_slots: list[list[int]]) -> list[list[int]]:
        return []
       

solution = Solution()
input_example = [[1,3],[2,6],[8,10],[15,18]]
output = solution.merge(input_example)
print(output)  # Expected: [[1,6],[8,10],[15,18]]


class Solution:
    def sortArray(self, nums: list[int]) -> list[int]:
        # Quick Sort using recursion
        if len(nums) <= 1:
            return nums  # Base case: already sorted
        
        pivot = nums[len(nums) // 2]  # Choose middle element as pivot
        left = [x for x in nums if x < pivot]
        mid = [x for x in nums if x == pivot]
        right = [x for x in nums if x > pivot]
        
        # Recursively sort left and right
        return self.sortArray(left) + mid + self.sortArray(right)
nums = [3,6,8,10,1,2,1]
print(Solution().sortArray(nums))
 