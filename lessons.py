"""Original teaching material for the LectureLite demonstration."""

LESSONS = [
    {
        "id": "01", "title": "Thinking in Algorithms", "topic": "Foundations",
        "color": "#b7a7ff", "symbol": "⌘", "minutes": 36,
        "slides": [
            ("From problem to procedure", "An algorithm is a finite sequence of steps that transforms an input into an output. Imagine sorting a pile of exam papers by roll number. The papers are the input and the ordered pile is the output."),
            ("Define the contract", "Before writing steps, specify what goes in and what comes out. For a search, the input is a list and a target. The output can be the position of the target or a clear indication that it is absent."),
            ("Linear search", "Start at the first item. Compare it with the target. If it matches, return its position. Otherwise move to the next item. If you reach the end, report that the target is absent."),
            ("Trace an example", "Take the list eight, three, six, one. Search for six. Compare eight with six, then three with six, then six with six. The target is at index two when counting from zero."),
            ("Reason about cost", "In the worst case, linear search examines every item. Doubling the list length can double the number of comparisons. We describe this growth as order n."),
            ("Binary search", "When a list is sorted, inspect its middle item. If the target is smaller, continue in the left half. If it is larger, continue in the right half. Repeat until found or the interval is empty."),
            ("Check the boundaries", "Test an empty list, a list with one item, a missing target and a target at each end. Boundary cases reveal mistakes that ordinary examples can hide."),
            ("Practice one", "On paper, write steps to find the smallest number in a list. Trace your steps on seven, four, nine, two. Spend eight minutes developing and checking your procedure."),
            ("Practice two", "Write a binary search trace for the target eleven in the sorted list two, five, seven, eleven, thirteen, seventeen, nineteen. Record the interval after every comparison. Spend eight minutes on this exercise."),
            ("Practice three", "Design tests for a function that returns the second largest distinct number. Consider repeated values and lists with fewer than two distinct values. Spend eight minutes writing expected results."),
            ("Practice four", "Compare two methods for finding duplicates in a list. One compares every pair. The other records values already seen. Spend eight minutes describing their time and memory tradeoffs."),
            ("Review", "A useful algorithm has a clear contract, a repeatable procedure and tests for edge cases. Choose a small problem and explain your solution aloud before implementing it.")
        ]
    },
    {
        "id": "02", "title": "Python Data Structures", "topic": "Python",
        "color": "#79c8b8", "symbol": "▤", "minutes": 6,
        "slides": [
            ("Choose a container", "Python offers lists, tuples, dictionaries and sets. The best choice depends on how you need to access and update your data."),
            ("Lists and tuples", "A list stores an ordered sequence and can change. A tuple is also ordered but its positions cannot be reassigned. Use a list for a changing reading queue and a tuple for a fixed coordinate."),
            ("Dictionaries", "A dictionary associates keys with values. A course catalog might map a lecture identifier to its title. Each key is unique. Assigning a value to an existing key replaces the previous value."),
            ("Sets", "A set holds distinct values. It is useful for checking whether a student has completed a lecture. Adding the same identifier twice does not create a duplicate."),
            ("Practice", "Design a course tracker using a dictionary for titles and a set for completed identifiers. Describe how you would add a lecture and mark it complete.")
        ]
    },
    {
        "id": "03", "title": "Understanding Functions", "topic": "Python",
        "color": "#e4b777", "symbol": "ƒ", "minutes": 6,
        "slides": [
            ("A reusable operation", "A function groups steps under a name. Parameters describe the inputs and a return value communicates the result to the caller."),
            ("Parameters", "A function that calculates a rectangle area can accept width and height. Keeping inputs explicit makes the function easier to reuse and test."),
            ("Return values", "Returning a value lets the caller use it in another expression. Printing a value displays it to a person. A function can return a result without printing anything."),
            ("Local variables", "Variables created inside a function normally belong to that function call. Clear local names make it easier to understand the calculation."),
            ("Practice", "Design a function that converts minutes to seconds. Test zero, one and ninety minutes. Decide how the function should respond to a negative input.")
        ]
    },
    {
        "id": "04", "title": "Relational Data Basics", "topic": "Databases",
        "color": "#8eb9ed", "symbol": "▦", "minutes": 6,
        "slides": [
            ("Tables and rows", "A relational database organizes information into tables. A row represents one record and a column represents an attribute, such as a lecture title."),
            ("Identifiers", "A primary key uniquely identifies a row. A lecture identifier remains useful even if the lecture title changes."),
            ("Relationships", "A course can contain many lectures. Each lecture can store the identifier of its course. This relationship connects records without repeating the whole course description."),
            ("Queries", "A query selects information from a table. Filtering by course identifier returns the lectures belonging to that course. Sorting by position puts them in teaching order."),
            ("Practice", "Sketch tables for courses and lectures. Include a key for each table and a field connecting each lecture to its course.")
        ]
    },
    {
        "id": "05", "title": "Networks for Beginners", "topic": "Systems",
        "color": "#e59ca8", "symbol": "◎", "minutes": 6,
        "slides": [
            ("Request and response", "A browser requests a resource from a server. The server sends a response containing a status and possibly a body. A lecture page can request its title and lesson content this way."),
            ("Bandwidth", "Bandwidth describes how much data can travel per second. A higher bitrate video needs more data each second. If the connection cannot keep up, playback may pause to buffer."),
            ("Latency", "Latency describes delay before data begins arriving. A connection can have high bandwidth and still feel slow when many small requests happen in sequence."),
            ("Data budgets", "Estimate usage by multiplying bitrate by seconds and dividing by eight to convert bits to bytes. A two hour stream at half a megabit per second uses about four hundred and fifty megabytes before overhead."),
            ("Practice", "Compare two streams at three hundred and eight hundred kilobits per second for one hour. Calculate their approximate usage and discuss when a student might choose each.")
        ]
    },
    {
        "id": "06", "title": "Testing Your Programs", "topic": "Engineering",
        "color": "#b4ce8b", "symbol": "✓", "minutes": 6,
        "slides": [
            ("Expected behavior", "A test compares the behavior of a program with an expected result. Start by describing the input and the output you expect."),
            ("Normal cases", "A normal case uses typical input. For a function adding two numbers, two and three should produce five."),
            ("Boundary cases", "Boundary cases explore edges. Test zero, negative values and large values where they are meaningful. Empty collections are another useful boundary."),
            ("Regression tests", "When you fix a bug, add a test that would have exposed it. Running that test after future changes helps you notice if the problem returns."),
            ("Practice", "Write five test cases for a lecture duration calculator. Include a normal duration, zero, a fractional minute and invalid inputs. Explain the expected behavior for each.")
        ]
    }
]
