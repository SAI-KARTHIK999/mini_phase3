import React, { useState, useEffect } from 'react';
import CppCompiler from '../components/CppCompiler';
import './Practice.css';

const Practice = () => {
  const [view, setView] = useState('categories'); // 'categories', 'problems', 'compiler'
  const [selectedDifficulty, setSelectedDifficulty] = useState(null);
  const [selectedQuestion, setSelectedQuestion] = useState(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    setIsVisible(true);
  }, []);

  // DSA Questions Database
  const questions = {
    Easy: [
      {
        id: 1,
        title: 'Two Sum',
        description: 'Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.',
        example: 'Input: nums = [2,7,11,15], target = 9\nOutput: [0,1]\nExplanation: Because nums[0] + nums[1] == 9, we return [0, 1].',
        template: 'function twoSum(nums, target) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[2,7,11,15], 9', expected: '[0,1]' },
          { input: '[3,2,4], 6', expected: '[1,2]' },
          { input: '[3,3], 6', expected: '[0,1]' }
        ]
      },
      {
        id: 2,
        title: 'Palindrome Number',
        description: 'Given an integer x, return true if x is a palindrome, and false otherwise.',
        example: 'Input: x = 121\nOutput: true\nExplanation: 121 reads as 121 from left to right and from right to left.',
        template: 'function isPalindrome(x) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '121', expected: 'true' },
          { input: '-121', expected: 'false' },
          { input: '10', expected: 'false' }
        ]
      },
      {
        id: 3,
        title: 'Reverse String',
        description: 'Write a function that reverses a string. The input string is given as an array of characters s.',
        example: 'Input: s = ["h","e","l","l","o"]\nOutput: ["o","l","l","e","h"]',
        template: 'function reverseString(s) {\n    // Your code here\n    return s;\n}',
        testCases: [
          { input: '["h","e","l","l","o"]', expected: '["o","l","l","e","h"]' },
          { input: '["H","a","n","n","a","h"]', expected: '["h","a","n","n","a","H"]' }
        ]
      },
      {
        id: 4,
        title: 'Valid Parentheses',
        description: 'Given a string s containing just the characters \'(\', \')\', \'{\', \'}\', \'[\' and \']\', determine if the input string is valid.',
        example: 'Input: s = "()"\nOutput: true',
        template: 'function isValid(s) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '"()"', expected: 'true' },
          { input: '"()[]{}"', expected: 'true' },
          { input: '"(]"', expected: 'false' }
        ]
      },
      {
        id: 5,
        title: 'Maximum Subarray',
        description: 'Given an integer array nums, find the contiguous subarray (containing at least one number) which has the largest sum and return its sum.',
        example: 'Input: nums = [-2,1,-3,4,-1,2,1,-5,4]\nOutput: 6\nExplanation: [4,-1,2,1] has the largest sum = 6.',
        template: 'function maxSubArray(nums) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[-2,1,-3,4,-1,2,1,-5,4]', expected: '6' },
          { input: '[1]', expected: '1' },
          { input: '[5,4,-1,7,8]', expected: '23' }
        ]
      },
      {
        id: 16,
        title: 'Roman to Integer',
        description: 'Given a roman numeral, convert it to an integer.',
        example: 'Input: s = "III"\nOutput: 3',
        template: 'function romanToInt(s) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '"III"', expected: '3' },
          { input: '"LVIII"', expected: '58' },
          { input: '"MCMXCIV"', expected: '1994' }
        ]
      },
      {
        id: 17,
        title: 'Remove Duplicates from Sorted Array',
        description: 'Given an integer array nums sorted in non-decreasing order, remove the duplicates in-place such that each unique element appears only once.',
        example: 'Input: nums = [1,1,2]\nOutput: 2, nums = [1,2,_]',
        template: 'function removeDuplicates(nums) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[1,1,2]', expected: '2' },
          { input: '[0,0,1,1,1,2,2,3,3,4]', expected: '5' }
        ]
      },
      {
        id: 18,
        title: 'Best Time to Buy and Sell Stock',
        description: 'You are given an array prices where prices[i] is the price of a given stock on the ith day. Find the maximum profit you can achieve.',
        example: 'Input: prices = [7,1,5,3,6,4]\nOutput: 5',
        template: 'function maxProfit(prices) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[7,1,5,3,6,4]', expected: '5' },
          { input: '[7,6,4,3,1]', expected: '0' }
        ]
      },
      {
        id: 19,
        title: 'Climbing Stairs',
        description: 'You are climbing a staircase. It takes n steps to reach the top. Each time you can either climb 1 or 2 steps. In how many distinct ways can you climb to the top?',
        example: 'Input: n = 3\nOutput: 3',
        template: 'function climbStairs(n) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '2', expected: '2' },
          { input: '3', expected: '3' },
          { input: '5', expected: '8' }
        ]
      },
      {
        id: 20,
        title: 'Merge Two Sorted Lists',
        description: 'Merge two sorted linked lists and return it as a sorted list.',
        example: 'Input: l1 = [1,2,4], l2 = [1,3,4]\nOutput: [1,1,2,3,4,4]',
        template: 'function mergeTwoLists(l1, l2) {\n    // Your code here\n    return null;\n}',
        testCases: [
          { input: '[1,2,4], [1,3,4]', expected: '[1,1,2,3,4,4]' },
          { input: '[], []', expected: '[]' }
        ]
      },
      {
        id: 21,
        title: 'Symmetric Tree',
        description: 'Given the root of a binary tree, check whether it is a mirror of itself.',
        example: 'Input: root = [1,2,2,3,4,4,3]\nOutput: true',
        template: 'function isSymmetric(root) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '[1,2,2,3,4,4,3]', expected: 'true' },
          { input: '[1,2,2,null,3,null,3]', expected: 'false' }
        ]
      },
      {
        id: 22,
        title: 'Maximum Depth of Binary Tree',
        description: 'Given the root of a binary tree, return its maximum depth.',
        example: 'Input: root = [3,9,20,null,null,15,7]\nOutput: 3',
        template: 'function maxDepth(root) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[3,9,20,null,null,15,7]', expected: '3' },
          { input: '[1,null,2]', expected: '2' }
        ]
      },
      {
        id: 23,
        title: 'Same Tree',
        description: 'Given the roots of two binary trees p and q, write a function to check if they are the same or not.',
        example: 'Input: p = [1,2,3], q = [1,2,3]\nOutput: true',
        template: 'function isSameTree(p, q) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '[1,2,3], [1,2,3]', expected: 'true' },
          { input: '[1,2], [1,null,2]', expected: 'false' }
        ]
      },
      {
        id: 24,
        title: 'Path Sum',
        description: 'Given the root of a binary tree and an integer targetSum, return true if the tree has a root-to-leaf path such that adding up all the values along the path equals targetSum.',
        example: 'Input: root = [5,4,8,11,null,13,4,7,2,null,null,null,1], targetSum = 22\nOutput: true',
        template: 'function hasPathSum(root, targetSum) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '[5,4,8,11,null,13,4,7,2,null,null,null,1], 22', expected: 'true' },
          { input: '[1,2,3], 5', expected: 'false' }
        ]
      },
      {
        id: 25,
        title: 'Binary Tree Inorder Traversal',
        description: 'Given the root of a binary tree, return the inorder traversal of its nodes\' values.',
        example: 'Input: root = [1,null,2,3]\nOutput: [1,3,2]',
        template: 'function inorderTraversal(root) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[1,null,2,3]', expected: '[1,3,2]' },
          { input: '[]', expected: '[]' }
        ]
      }
    ],
    Medium: [
      {
        id: 6,
        title: 'Longest Palindromic Substring',
        description: 'Given a string s, return the longest palindromic substring in s.',
        example: 'Input: s = "babad"\nOutput: "bab"\nExplanation: "aba" is also a valid answer.',
        template: 'function longestPalindrome(s) {\n    // Your code here\n    return "";\n}',
        testCases: [
          { input: '"babad"', expected: '"bab" or "aba"' },
          { input: '"cbbd"', expected: '"bb"' },
          { input: '"a"', expected: '"a"' }
        ]
      },
      {
        id: 7,
        title: 'Container With Most Water',
        description: 'You are given an integer array height of length n. Find two lines that together with the x-axis form a container, such that the container contains the most water.',
        example: 'Input: height = [1,8,6,2,5,4,8,3,7]\nOutput: 49',
        template: 'function maxArea(height) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[1,8,6,2,5,4,8,3,7]', expected: '49' },
          { input: '[1,1]', expected: '1' }
        ]
      },
      {
        id: 8,
        title: '3Sum',
        description: 'Given an integer array nums, return all the triplets [nums[i], nums[j], nums[k]] such that i != j, i != k, and j != k, and nums[i] + nums[j] + nums[k] == 0.',
        example: 'Input: nums = [-1,0,1,2,-1,-4]\nOutput: [[-1,-1,2],[-1,0,1]]',
        template: 'function threeSum(nums) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[-1,0,1,2,-1,-4]', expected: '[[-1,-1,2],[-1,0,1]]' },
          { input: '[0,1,1]', expected: '[]' },
          { input: '[0,0,0]', expected: '[[0,0,0]]' }
        ]
      },
      {
        id: 9,
        title: 'Longest Substring Without Repeating Characters',
        description: 'Given a string s, find the length of the longest substring without repeating characters.',
        example: 'Input: s = "abcabcbb"\nOutput: 3\nExplanation: The answer is "abc", with the length of 3.',
        template: 'function lengthOfLongestSubstring(s) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '"abcabcbb"', expected: '3' },
          { input: '"bbbbb"', expected: '1' },
          { input: '"pwwkew"', expected: '3' }
        ]
      },
      {
        id: 10,
        title: 'Add Two Numbers',
        description: 'You are given two non-empty linked lists representing two non-negative integers. The digits are stored in reverse order. Add the two numbers and return the sum as a linked list.',
        example: 'Input: l1 = [2,4,3], l2 = [5,6,4]\nOutput: [7,0,8]\nExplanation: 342 + 465 = 807.',
        template: 'function addTwoNumbers(l1, l2) {\n    // Your code here\n    return null;\n}',
        testCases: [
          { input: '[2,4,3], [5,6,4]', expected: '[7,0,8]' },
          { input: '[0], [0]', expected: '[0]' },
          { input: '[9,9,9,9,9,9,9], [9,9,9,9]', expected: '[8,9,9,9,0,0,0,1]' }
        ]
      },
      {
        id: 26,
        title: 'Group Anagrams',
        description: 'Given an array of strings strs, group the anagrams together.',
        example: 'Input: strs = ["eat","tea","tan","ate","nat","bat"]\nOutput: [["bat"],["nat","tan"],["ate","eat","tea"]]',
        template: 'function groupAnagrams(strs) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '["eat","tea","tan","ate","nat","bat"]', expected: 'grouped anagrams' },
          { input: '[""]', expected: '[[""]]' }
        ]
      },
      {
        id: 27,
        title: 'Product of Array Except Self',
        description: 'Given an integer array nums, return an array answer such that answer[i] is equal to the product of all the elements of nums except nums[i].',
        example: 'Input: nums = [1,2,3,4]\nOutput: [24,12,8,6]',
        template: 'function productExceptSelf(nums) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[1,2,3,4]', expected: '[24,12,8,6]' },
          { input: '[-1,1,0,-3,3]', expected: '[0,0,9,0,0]' }
        ]
      },
      {
        id: 28,
        title: 'Top K Frequent Elements',
        description: 'Given an integer array nums and an integer k, return the k most frequent elements.',
        example: 'Input: nums = [1,1,1,2,2,3], k = 2\nOutput: [1,2]',
        template: 'function topKFrequent(nums, k) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[1,1,1,2,2,3], 2', expected: '[1,2]' },
          { input: '[1], 1', expected: '[1]' }
        ]
      },
      {
        id: 29,
        title: 'Word Search',
        description: 'Given an m x n grid of characters board and a string word, return true if word exists in the grid.',
        example: 'Input: board = [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], word = "ABCCED"\nOutput: true',
        template: 'function exist(board, word) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '[["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], "ABCCED"', expected: 'true' },
          { input: '[["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]], "SEE"', expected: 'true' }
        ]
      },
      {
        id: 30,
        title: 'Rotate Image',
        description: 'You are given an n x n 2D matrix representing an image, rotate the image by 90 degrees (clockwise).',
        example: 'Input: matrix = [[1,2,3],[4,5,6],[7,8,9]]\nOutput: [[7,4,1],[8,5,2],[9,6,3]]',
        template: 'function rotate(matrix) {\n    // Your code here\n    return;\n}',
        testCases: [
          { input: '[[1,2,3],[4,5,6],[7,8,9]]', expected: 'rotated matrix' },
          { input: '[[5,1,9,11],[2,4,8,10],[13,3,6,7],[15,14,12,16]]', expected: 'rotated matrix' }
        ]
      },
      {
        id: 31,
        title: 'Spiral Matrix',
        description: 'Given an m x n matrix, return all elements of the matrix in spiral order.',
        example: 'Input: matrix = [[1,2,3],[4,5,6],[7,8,9]]\nOutput: [1,2,3,6,9,8,7,4,5]',
        template: 'function spiralOrder(matrix) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[[1,2,3],[4,5,6],[7,8,9]]', expected: '[1,2,3,6,9,8,7,4,5]' },
          { input: '[[1,2,3,4],[5,6,7,8],[9,10,11,12]]', expected: '[1,2,3,4,8,12,11,10,9,5,6,7]' }
        ]
      },
      {
        id: 32,
        title: 'Set Matrix Zeroes',
        description: 'Given an m x n integer matrix matrix, if an element is 0, set its entire row and column to 0\'s.',
        example: 'Input: matrix = [[1,1,1],[1,0,1],[1,1,1]]\nOutput: [[1,0,1],[0,0,0],[1,0,1]]',
        template: 'function setZeroes(matrix) {\n    // Your code here\n    return;\n}',
        testCases: [
          { input: '[[1,1,1],[1,0,1],[1,1,1]]', expected: 'modified matrix' },
          { input: '[[0,1,2,0],[3,4,5,2],[1,3,1,5]]', expected: 'modified matrix' }
        ]
      },
      {
        id: 33,
        title: 'Longest Increasing Subsequence',
        description: 'Given an integer array nums, return the length of the longest strictly increasing subsequence.',
        example: 'Input: nums = [10,9,2,5,3,7,101,18]\nOutput: 4',
        template: 'function lengthOfLIS(nums) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[10,9,2,5,3,7,101,18]', expected: '4' },
          { input: '[0,1,0,3,2,3]', expected: '4' }
        ]
      },
      {
        id: 34,
        title: 'Coin Change',
        description: 'You are given an integer array coins representing coins of different denominations and an integer amount representing a total amount of money. Return the fewest number of coins that you need to make up that amount.',
        example: 'Input: coins = [1,2,5], amount = 11\nOutput: 3',
        template: 'function coinChange(coins, amount) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[1,2,5], 11', expected: '3' },
          { input: '[2], 3', expected: '-1' }
        ]
      },
      {
        id: 35,
        title: 'House Robber',
        description: 'You are a professional robber planning to rob houses along a street. Each house has a certain amount of money stashed. Return the maximum amount of money you can rob tonight.',
        example: 'Input: nums = [2,7,9,3,1]\nOutput: 12',
        template: 'function rob(nums) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[2,7,9,3,1]', expected: '12' },
          { input: '[2,1,1,2]', expected: '4' }
        ]
      }
    ],
    Hard: [
      {
        id: 11,
        title: 'Median of Two Sorted Arrays',
        description: 'Given two sorted arrays nums1 and nums2 of size m and n respectively, return the median of the two sorted arrays.',
        example: 'Input: nums1 = [1,3], nums2 = [2]\nOutput: 2.00000\nExplanation: merged array = [1,2,3] and median is 2.',
        template: 'function findMedianSortedArrays(nums1, nums2) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[1,3], [2]', expected: '2.0' },
          { input: '[1,2], [3,4]', expected: '2.5' }
        ]
      },
      {
        id: 12,
        title: 'Merge k Sorted Lists',
        description: 'You are given an array of k linked-lists lists, each linked-list is sorted in ascending order. Merge all the linked-lists into one sorted linked-list and return it.',
        example: 'Input: lists = [[1,4,5],[1,3,4],[2,6]]\nOutput: [1,1,2,3,4,4,5,6]',
        template: 'function mergeKLists(lists) {\n    // Your code here\n    return null;\n}',
        testCases: [
          { input: '[[1,4,5],[1,3,4],[2,6]]', expected: '[1,1,2,3,4,4,5,6]' },
          { input: '[]', expected: '[]' },
          { input: '[[]]', expected: '[]' }
        ]
      },
      {
        id: 13,
        title: 'Trapping Rain Water',
        description: 'Given n non-negative integers representing an elevation map where the width of each bar is 1, compute how much water it can trap after raining.',
        example: 'Input: height = [0,1,0,2,1,0,1,3,2,1,2,1]\nOutput: 6',
        template: 'function trap(height) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '[0,1,0,2,1,0,1,3,2,1,2,1]', expected: '6' },
          { input: '[4,2,0,3,2,5]', expected: '9' }
        ]
      },
      {
        id: 14,
        title: 'N-Queens',
        description: 'The n-queens puzzle is the problem of placing n queens on an n x n chessboard such that no two queens attack each other. Given an integer n, return all distinct solutions to the n-queens puzzle.',
        example: 'Input: n = 4\nOutput: [[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]]',
        template: 'function solveNQueens(n) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '4', expected: '2 solutions' },
          { input: '1', expected: '1 solution' }
        ]
      },
      {
        id: 15,
        title: 'Edit Distance',
        description: 'Given two strings word1 and word2, return the minimum number of operations required to convert word1 to word2. You have three operations: insert, delete, or replace a character.',
        example: 'Input: word1 = "horse", word2 = "ros"\nOutput: 3\nExplanation: horse -> rorse -> rose -> ros',
        template: 'function minDistance(word1, word2) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '"horse", "ros"', expected: '3' },
          { input: '"intention", "execution"', expected: '5' }
        ]
      },
      {
        id: 36,
        title: 'Regular Expression Matching',
        description: 'Given an input string s and a pattern p, implement regular expression matching with support for \'.\' and \'*\'.',
        example: 'Input: s = "aa", p = "a*"\nOutput: true',
        template: 'function isMatch(s, p) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '"aa", "a"', expected: 'false' },
          { input: '"aa", "a*"', expected: 'true' }
        ]
      },
      {
        id: 37,
        title: 'Wildcard Matching',
        description: 'Given an input string (s) and a pattern (p), implement wildcard pattern matching with support for \'?\' and \'*\'.',
        example: 'Input: s = "aa", p = "*"\nOutput: true',
        template: 'function isMatchWildcard(s, p) {\n    // Your code here\n    return false;\n}',
        testCases: [
          { input: '"aa", "a"', expected: 'false' },
          { input: '"aa", "*"', expected: 'true' }
        ]
      },
      {
        id: 38,
        title: 'Longest Valid Parentheses',
        description: 'Given a string containing just the characters \'(\' and \')\', find the length of the longest valid (well-formed) parentheses substring.',
        example: 'Input: s = "(()"\nOutput: 2',
        template: 'function longestValidParentheses(s) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '"(()"', expected: '2' },
          { input: '")()())"', expected: '4' }
        ]
      },
      {
        id: 39,
        title: 'Minimum Window Substring',
        description: 'Given two strings s and t of lengths m and n respectively, return the minimum window substring of s such that every character in t (including duplicates) is included in the window.',
        example: 'Input: s = "ADOBECODEBANC", t = "ABC"\nOutput: "BANC"',
        template: 'function minWindow(s, t) {\n    // Your code here\n    return "";\n}',
        testCases: [
          { input: '"ADOBECODEBANC", "ABC"', expected: '"BANC"' },
          { input: '"a", "a"', expected: '"a"' }
        ]
      },
      {
        id: 40,
        title: 'Sliding Window Maximum',
        description: 'You are given an array of integers nums, there is a sliding window of size k which is moving from the very left of the array to the very right.',
        example: 'Input: nums = [1,3,-1,-3,5,3,6,7], k = 3\nOutput: [3,3,5,5,6,7]',
        template: 'function maxSlidingWindow(nums, k) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[1,3,-1,-3,5,3,6,7], 3', expected: '[3,3,5,5,6,7]' },
          { input: '[1], 1', expected: '[1]' }
        ]
      },
      {
        id: 41,
        title: 'Serialize and Deserialize Binary Tree',
        description: 'Design an algorithm to serialize and deserialize a binary tree.',
        example: 'Input: root = [1,2,3,null,null,4,5]\nOutput: [1,2,3,null,null,4,5]',
        template: 'function serialize(root) {\n    // Your code here\n    return "";\n}\n\nfunction deserialize(data) {\n    // Your code here\n    return null;\n}',
        testCases: [
          { input: '[1,2,3,null,null,4,5]', expected: 'serialized/deserialized' }
        ]
      },
      {
        id: 42,
        title: 'Word Ladder',
        description: 'A transformation sequence from word beginWord to word endWord using a dictionary wordList is a sequence of words such that only one letter is different at a time.',
        example: 'Input: beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log","cog"]\nOutput: 5',
        template: 'function ladderLength(beginWord, endWord, wordList) {\n    // Your code here\n    return 0;\n}',
        testCases: [
          { input: '"hit", "cog", ["hot","dot","dog","lot","log","cog"]', expected: '5' }
        ]
      },
      {
        id: 43,
        title: 'LRU Cache',
        description: 'Design a data structure that follows the constraints of a Least Recently Used (LRU) cache.',
        example: 'Implement LRUCache class with get and put operations',
        template: 'class LRUCache {\n    constructor(capacity) {\n        // Your code here\n    }\n    \n    get(key) {\n        // Your code here\n        return -1;\n    }\n    \n    put(key, value) {\n        // Your code here\n    }\n}',
        testCases: [
          { input: 'capacity = 2', expected: 'LRU cache operations' }
        ]
      },
      {
        id: 44,
        title: 'Merge Intervals',
        description: 'Given an array of intervals where intervals[i] = [starti, endi], merge all overlapping intervals.',
        example: 'Input: intervals = [[1,3],[2,6],[8,10],[15,18]]\nOutput: [[1,6],[8,10],[15,18]]',
        template: 'function merge(intervals) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[[1,3],[2,6],[8,10],[15,18]]', expected: '[[1,6],[8,10],[15,18]]' },
          { input: '[[1,4],[4,5]]', expected: '[[1,5]]' }
        ]
      },
      {
        id: 45,
        title: 'Insert Interval',
        description: 'You are given an array of non-overlapping intervals intervals and a new interval. Insert the new interval into intervals.',
        example: 'Input: intervals = [[1,3],[6,9]], newInterval = [2,5]\nOutput: [[1,5],[6,9]]',
        template: 'function insert(intervals, newInterval) {\n    // Your code here\n    return [];\n}',
        testCases: [
          { input: '[[1,3],[6,9]], [2,5]', expected: '[[1,5],[6,9]]' },
          { input: '[[1,2],[3,5],[6,7],[8,10],[12,16]], [4,8]', expected: '[[1,2],[3,10],[12,16]]' }
        ]
      }
    ]
  };

  const handleCategorySelect = (difficulty) => {
    setSelectedDifficulty(difficulty);
    setSelectedQuestion(null);
    setView('problems');
  };

  const handleCodeIt = (question) => {
    setSelectedQuestion(question);
    setView('compiler');
  };

  const handleBackToCategories = () => {
    setView('categories');
    setSelectedDifficulty(null);
    setSelectedQuestion(null);
  };

  const handleBackToProblems = () => {
    setView('problems');
  };

  // Category Selection View
  if (view === 'categories') {
    return (
      <div className={`practice-container ${isVisible ? 'fade-in' : ''}`}>
        <div className="practice-categories-view">
          <div className="categories-header">
            <h1>Choose Your Challenge</h1>
            <p>Select a difficulty level to get started</p>
          </div>
          <div className="categories-grid">
            <div 
              className="category-card easy"
              onClick={() => handleCategorySelect('Easy')}
            >
              <div className="category-icon">🟢</div>
              <h2>Easy</h2>
              <p>Perfect for beginners</p>
              <div className="category-stats">
                <span>{questions.Easy.length} Problems</span>
              </div>
            </div>
            <div 
              className="category-card medium"
              onClick={() => handleCategorySelect('Medium')}
            >
              <div className="category-icon">🟡</div>
              <h2>Medium</h2>
              <p>Build your problem-solving skills</p>
              <div className="category-stats">
                <span>{questions.Medium.length} Problems</span>
              </div>
            </div>
            <div 
              className="category-card hard"
              onClick={() => handleCategorySelect('Hard')}
            >
              <div className="category-icon">🔴</div>
              <h2>Hard</h2>
              <p>Master advanced algorithms</p>
              <div className="category-stats">
                <span>{questions.Hard.length} Problems</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Problems List View
  if (view === 'problems') {
    const difficultyQuestions = questions[selectedDifficulty] || [];
    return (
      <div className={`practice-container ${isVisible ? 'fade-in' : ''}`}>
        <div className="practice-problems-view">
          <button className="back-button" onClick={handleBackToCategories}>
            ← Back to Categories
          </button>
          <div className="problems-header">
            <span className={`difficulty-badge-problems ${selectedDifficulty.toLowerCase()}`}>
              {selectedDifficulty}
            </span>
            <h1>{selectedDifficulty} Problems</h1>
            <p>Select a problem to start coding</p>
          </div>
          <div className="problems-list">
            {difficultyQuestions.map((question, index) => (
              <div key={question.id || index} className="problem-item">
                <div className="problem-info">
                  <span className="problem-number">{index + 1}</span>
                  <span className="problem-title">{question.title}</span>
                </div>
                <button 
                  className="code-it-button-small"
                  onClick={() => handleCodeIt(question)}
                >
                  Code It
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // Compiler View
  if (view === 'compiler') {
    return (
      <div className={`practice-container ${isVisible ? 'fade-in' : ''}`}>
        <div className="practice-compiler-view">
          <button className="back-button" onClick={handleBackToProblems}>
            ← Back to Problems
          </button>
          <CppCompiler 
            initialDifficulty={selectedDifficulty}
            initialQuestion={selectedQuestion}
          />
        </div>
      </div>
    );
  }

  return null;
};

export default Practice;
