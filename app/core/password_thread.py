"""The thread reserved for computing passwords (BE-102, ADR-0045).

A bcrypt computation takes about 0.25 s of processor, so it never runs inside the event loop. The
default executor of the loop does not serve either: with one processor it has five threads, and
five passwords at once leave the loop about a sixth of it, so everybody waits again. The name
resolution of the loop also uses that executor, and would queue behind the passwords.

When the server stops, the passwords in the queue are still computed, because uvicorn waits for
the requests under way. If it is cut short, the ones that had not started are dropped with their
request. Nothing is left half done: an account is stored only after its password is computed.
"""

import asyncio
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

# One, because with one processor several threads computing at once take it from the event loop,
# and the hosting plan does not say how many processors there are. With more than one processor
# nothing was measured: measure again before raising it (ADR-0045).
PASSWORD_THREADS = 1

_executor = ThreadPoolExecutor(max_workers=PASSWORD_THREADS, thread_name_prefix="password")


async def run_in_password_thread[*Ts, T](function: Callable[[*Ts], T], *args: *Ts) -> T:
    """Runs a password computation in the reserved thread and waits for its result.

    The computations go one at a time, in order of arrival, so the wait for a turn can be long.
    Call it with no database connection taken: a request that waits here with one keeps it from
    the others, and the pool runs out.

    Args:
        function: The synchronous computation to run.
        *args: Its positional arguments.

    Returns:
        T: What the function returns. An error it raises reaches the caller as it is.
    """
    return await asyncio.get_running_loop().run_in_executor(_executor, function, *args)
