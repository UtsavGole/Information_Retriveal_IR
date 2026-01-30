from collections import deque

class BFSQueue:
    """
    A simple in-memory FIFO queue for Breadth-First Search.
    Tracks visited URLs to avoid cycles and redundant processing.
    """
    
    def __init__(self):
        self.queue = deque()
        self.visited = set()

    def add_url(self, url):
        """
        Adds a URL to the queue if it hasn't been visited or queued yet.
        """
        if url not in self.visited:
            self.visited.add(url)
            self.queue.append(url)
            return True
        return False

    def get_next_url(self):
        """
        Retrieves the next URL from the queue.
        Returns None if queue is empty.
        """
        if self.queue:
            return self.queue.popleft()
        return None

    def is_empty(self):
        return len(self.queue) == 0

    def __len__(self):
        return len(self.queue)
