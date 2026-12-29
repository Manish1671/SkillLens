"""Operating system and network questions whose answers come from running the algorithm."""

# ruff: noqa: E501

from fractions import Fraction as F
from ipaddress import ip_address, ip_network

from app.seed.aptitude_bank import E, H, M, Row, row, text, unit

OS, CN = "operating-systems", "computer-networks"


def _listing(items) -> str:
    return ", ".join(map(str, items))


def waits(jobs: list[tuple[int, int]], policy: str, quantum: int = 0) -> list[int]:
    """Waiting time of each (arrival, length) job under a scheduling policy."""
    time, left, done = 0, [length for _, length in jobs], [0] * len(jobs)
    queue: list[int] = []
    seen: set[int] = set()

    def admit() -> None:
        for i in sorted(range(len(jobs)), key=lambda i: (jobs[i][0], i)):
            if i not in seen and jobs[i][0] <= time:
                seen.add(i)
                queue.append(i)

    while any(left):
        admit()
        if not queue:
            time += 1
            continue
        if policy == "sjf":
            queue.sort(key=lambda i: (jobs[i][1], jobs[i][0]))
        elif policy == "srtf":
            queue.sort(key=lambda i: (left[i], jobs[i][0]))
        job = queue.pop(0)
        run = {"rr": min(quantum, left[job]), "srtf": 1}.get(policy, left[job])
        for _ in range(run):
            time += 1
            admit()
        left[job] -= run
        if left[job]:
            queue.append(job)
        else:
            done[job] = time
    return [end - arrive - length for end, (arrive, length) in zip(done, jobs, strict=True)]


NAMES = {"fcfs": "first come, first served", "sjf": "shortest job first, without stopping a running job", "srtf": "shortest remaining time first", "rr": "round robin"}


def average_wait(title: str, level, policy: str, jobs: list[tuple[int, int]], quantum: int = 0) -> Row:
    each = waits(jobs, policy, quantum)
    average = F(sum(each), len(each))
    others = [F(sum(waits(jobs, p, 2)), len(jobs)) for p in ("fcfs", "sjf", "srtf", "rr") if p != policy]
    turnaround = average + F(sum(length for _, length in jobs), len(jobs))
    together = all(arrive == 0 for arrive, _ in jobs)
    shown = f"Jobs of {_listing(length for _, length in jobs)} ms arrive together, in that order." if together else f"Jobs of {_listing(length for _, length in jobs)} ms arrive at {_listing(arrive for arrive, _ in jobs)} ms."
    turn = f" with a time slice of {quantum} ms" if quantum else ""
    return row(OS, title, level, f"{shown} The CPU uses {NAMES[policy]}{turn}. What is the average waiting time?", average, [v for v in [*others, turnaround] if v > 0],
               f"The jobs wait {_listing(each)} ms. The average is {sum(each)} ÷ {len(each)}. Waiting time is finish − arrival − run time.", unit("ms"))


def faults(pages: list[int], frames: int, policy: str) -> int:
    memory: list[int] = []
    count = 0
    for i, page in enumerate(pages):
        if page in memory:
            if policy == "LRU":
                memory.remove(page)
                memory.append(page)
            continue
        count += 1
        if len(memory) == frames:
            rest = pages[i + 1 :]
            out = max(memory, key=lambda p: rest.index(p) if p in rest else 999) if policy == "Optimal" else memory[0]
            memory.remove(out)
        memory.append(page)
    return count


def page_faults(level, pages: list[int], frames: int, policy: str) -> Row:
    count = faults(pages, frames, policy)
    rule = {"FIFO": "throws out the page that came in first", "LRU": "throws out the page not used for the longest time", "Optimal": "throws out the page that will not be needed for the longest time"}[policy]
    return row(OS, f"{policy} faults, {frames} frames, {len(pages)} requests from {pages[0]}", level, f"Pages are requested in the order {_listing(pages)}. Memory has {frames} empty frames and uses {policy} replacement. How many page faults happen?", count,
               [faults(pages, frames, p) for p in ("FIFO", "LRU", "Optimal") if p != policy] + [count - 1, count + 2, len(set(pages))],
               f"{policy} {rule}. The first request for each page always faults. Going through the list gives {count} faults and {len(pages) - count} hits.")


def physical_address(page: int, size: int, table: dict[int, int], offset: int) -> Row:
    logical = page * size + offset
    answer = table[page] * size + offset
    shown = _listing(f"{p} → {f}" for p, f in table.items())
    return row(OS, f"Translating address {logical}", M, f"Pages are {size} bytes. The page table maps page to frame like this: {shown}. What is the physical address for logical address {logical}?", answer,
               [table[page] * size, logical + table[page], page * size + table[page], answer + size], f"{logical} ÷ {size} gives page {page} and offset {offset}. Frame {table[page]} starts at {table[page]} × {size}, then add the offset.")


def page_table_entries(address_bits: int, page_kb: int) -> Row:
    offset = 10 + page_kb.bit_length() - 1
    power = address_bits - offset
    return (OS, f"Entries for {address_bits}-bit addresses and {page_kb} KB pages", M, f"Addresses have {address_bits} bits and pages are {page_kb} KB. How many entries does a one-level page table need?", f"2^{power}",
            [f"2^{offset}", f"2^{address_bits}", f"2^{power - 2}"], f"{page_kb} KB is 2^{offset} bytes, so {offset} bits are the offset. The other {power} bits pick the page.")


def access_time(tlb: int, memory: int, hit: int) -> Row:
    time = F(hit, 100) * (tlb + memory) + F(100 - hit, 100) * (tlb + 2 * memory)
    return row(OS, f"Access time with a {hit}% TLB hit rate", H, f"A TLB lookup takes {tlb} ns and a memory access {memory} ns. The TLB hits {hit}% of the time, and the page table is in memory. What is the average time to read a value?", time,
               [tlb + memory, tlb + 2 * memory, F(hit, 100) * memory + F(100 - hit, 100) * 2 * memory], f"A hit costs {tlb + memory} ns. A miss costs {tlb + 2 * memory} ns, because memory is read twice.", unit("ns"))


def seek(head: int, wanted: list[int], policy: str) -> int:
    total, left = 0, wanted[:]
    while left:
        nxt = left[0] if policy == "FCFS" else min(left, key=lambda track: (abs(track - head), track))
        total, head = total + abs(nxt - head), nxt
        left.remove(nxt)
    return total


def disk(head: int, wanted: list[int], policy: str) -> Row:
    total = seek(head, wanted, policy)
    name = {"FCFS": "first come, first served", "SSTF": "shortest seek time first"}[policy]
    return row(OS, f"Disk head at {head}, {policy}", M, f"A disk head is at track {head}. Requests wait for tracks {_listing(wanted)}. How many tracks does the head cross with {name}?", total,
               [seek(head, wanted, "SSTF" if policy == "FCFS" else "FCFS"), max(wanted) - min(wanted), total + 10],
               "Go to each request in the order it came and add up the distances." if policy == "FCFS" else "Always go to the closest waiting track, then add up the distances.")


def fit(holes: list[int], need: int, policy: str) -> Row:
    able = [hole for hole in holes if hole >= need]
    answer = {"first": able[0], "best": min(able), "worst": max(able)}[policy]
    rule = {"first": "takes the first hole that is large enough", "best": "takes the smallest hole that is large enough", "worst": "takes the largest hole"}[policy]
    return row(OS, f"{policy.capitalize()} fit for {need} KB", E, f"Free holes in memory, in order, are {_listing(holes)} KB. A process needs {need} KB. Which hole does {policy} fit use?", answer, [hole for hole in holes if hole != answer],
               f"{policy.capitalize()} fit {rule}.", unit("KB"))


def forks(count: int) -> Row:
    return row(OS, f"{count} forks in a row", M, f"A program calls fork() {count} times in a row, with no conditions. How many processes are there in the end, counting the first?", 2**count, [2**count - 1, count + 1, 2 * count],
               f"Every process that exists makes a copy at each call, so the number doubles {count} times.")


def safe_processes(need: int, processes: int) -> Row:
    """Fewest instances so that no deadlock is possible."""
    least = processes * (need - 1) + 1
    return row(OS, f"{processes} processes needing {need} each", H, f"{processes} processes each need up to {need} units of the same resource, and take them one at a time. What is the smallest number of units that makes deadlock impossible?", least,
               [processes * need, processes * (need - 1), least + 2], f"At worst each holds {need - 1} and waits. One more than {processes} × {need - 1} lets somebody finish.")


OS_ROWS: list[Row] = [
    average_wait("Three jobs in order", E, "fcfs", [(0, 6), (0, 2), (0, 4)]),
    average_wait("Shortest first of four", E, "sjf", [(0, 6), (0, 8), (0, 7), (0, 3)]),
    average_wait("Round robin with slices of 2", M, "rr", [(0, 4), (0, 3), (0, 5)], 2),
    average_wait("Round robin with slices of 3", M, "rr", [(0, 5), (0, 4), (0, 3)], 3),
    average_wait("Late arrivals in order", M, "fcfs", [(0, 5), (1, 3), (2, 4)]),
    average_wait("Remaining time decides", H, "srtf", [(0, 8), (1, 4), (2, 9), (3, 5)]),
    average_wait("Short job arrives late", H, "srtf", [(0, 7), (2, 4), (4, 1), (5, 4)]),
    average_wait("Shortest job with arrivals", H, "sjf", [(0, 7), (2, 4), (4, 1), (5, 4)]),
    page_faults(M, [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3], 3, "FIFO"),
    page_faults(M, [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3], 3, "LRU"),
    page_faults(H, [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3], 3, "Optimal"),
    page_faults(M, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 3, "FIFO"),
    page_faults(H, [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5], 4, "FIFO"),
    page_faults(M, [2, 3, 2, 1, 5, 2, 4, 5, 3, 2], 3, "LRU"),
    physical_address(1, 1024, {0: 5, 1: 2, 2: 7}, 200),
    physical_address(2, 100, {0: 3, 1: 8, 2: 6}, 45),
    page_table_entries(32, 4),
    page_table_entries(16, 1),
    access_time(10, 100, 90),
    access_time(20, 100, 80),
    disk(50, [82, 170, 43, 140, 24, 16, 190], "FCFS"),
    disk(50, [82, 170, 43, 140, 24, 16, 190], "SSTF"),
    disk(100, [55, 58, 39, 18, 90], "SSTF"),
    fit([100, 500, 200, 300, 600], 212, "first"),
    fit([100, 500, 200, 300, 600], 212, "best"),
    fit([100, 500, 200, 300, 600], 212, "worst"),
    forks(3),
    forks(4),
    safe_processes(3, 4),
    safe_processes(2, 5),
]  # fmt: skip


def hosts(prefix: int) -> Row:
    count = 2 ** (32 - prefix) - 2
    return row(CN, f"Hosts in a /{prefix}", E, f"How many devices can have an address in a /{prefix} network?", count, [count + 2, count + 1, 2 ** (31 - prefix) - 2], f"{32 - prefix} bits are left for devices: 2^{32 - prefix} addresses, minus the network and broadcast addresses.")


def mask(prefix: int) -> Row:
    def show(bits: int) -> str:
        return str(ip_network(f"0.0.0.0/{bits}").netmask)

    return CN, f"Mask of a /{prefix}", E, f"Which subnet mask does /{prefix} mean?", show(prefix), [show(prefix + 1), show(prefix - 1), show(prefix + 2)], f"The first {prefix} bits are 1 and the others 0."


def network_of(address: str, prefix: int) -> Row:
    net = ip_network(f"{address}/{prefix}", strict=False)
    size = net.num_addresses
    start = net.network_address
    wrong = [start + size, start - size if int(start) % 256 >= size else start + 2 * size, ip_address(address.rsplit(".", 1)[0] + ".0"), start + size // 2]
    wrong = list(dict.fromkeys(str(w) for w in wrong if w != start))[:3]
    return CN, f"Network of {address}/{prefix}", M, f"A computer has the address {address}/{prefix}. What is its network address?", str(start), wrong, f"/{prefix} networks start every {size} addresses in the last part, and {address.rsplit('.', 1)[1]} falls in the block from {str(start).rsplit('.', 1)[1]}."


def broadcast_of(address: str, prefix: int) -> Row:
    net = ip_network(f"{address}/{prefix}", strict=False)
    last = net.broadcast_address
    wrong = list(dict.fromkeys(str(w) for w in (last - 1, net.network_address, last + 1, ip_address(address.rsplit(".", 1)[0] + ".255")) if w != last))[:3]
    return CN, f"Broadcast of {address}/{prefix}", M, f"What is the broadcast address of the network that holds {address}/{prefix}?", str(last), wrong, f"It is the last address in the block of {net.num_addresses} that starts at {net.network_address}."


def same_network(first: str, others: list[str], prefix: int) -> Row:
    home = ip_network(f"{first}/{prefix}", strict=False)
    inside = [o for o in others if ip_address(o) in home]
    assert len(inside) == 1
    return CN, f"Neighbour of {first}", M, f"Which address is in the same /{prefix} network as {first}?", inside[0], [o for o in others if o != inside[0]], f"The network runs from {home.network_address} to {home.broadcast_address}."


def split_network(old: int, needed: int) -> Row:
    extra = (needed - 1).bit_length()
    return CN, f"Cutting a /{old} into {needed}", M, f"You must split a /{old} network into at least {needed} equal parts. What prefix does each part get?", f"/{old + extra}", [f"/{old + extra - 1}", f"/{old + extra + 1}", f"/{old - extra}"], f"{extra} more bits give 2^{extra} = {2**extra} parts."


def send_time(kilobytes: int, megabits: int) -> Row:
    ms = F(kilobytes * 1000 * 8, megabits * 1000)
    return row(CN, f"Sending {kilobytes} KB at {megabits} Mbps", E, f"How long does it take to put {kilobytes} KB (1 KB = 1000 bytes) on a {megabits} Mbps link?", ms, [ms / 8, ms * 8, ms * 2], f"{kilobytes} KB is {kilobytes * 8} kilobits. A byte has 8 bits.", unit("ms"))


def link_use(frame_ms: int, delay_ms: int) -> Row:
    use = F(100 * frame_ms, frame_ms + 2 * delay_ms)
    return row(CN, f"Stop and wait, {frame_ms} ms and {delay_ms} ms", H, f"With stop-and-wait, a frame takes {frame_ms} ms to send and {delay_ms} ms to travel one way. The reply takes no time to send. What share of the time is the link busy sending?", use,
               [F(100 * frame_ms, frame_ms + delay_ms), 100 - use, use / 2], f"Each round takes {frame_ms} + 2 × {delay_ms} = {frame_ms + 2 * delay_ms} ms, and only {frame_ms} ms of it is sending.", lambda v: f"{v}%")


def window_for(rate: int, delay: int, frame: int) -> Row:
    """Frames in flight that keep a link full: rate Mbps, round trip ms, frame bytes."""
    frames = F(rate * 1000 * delay, frame * 8)
    return row(CN, f"Filling a {rate} Mbps link", H, f"A link runs at {rate} Mbps with a round trip of {delay} ms. Frames are {frame} bytes. How many frames must be on their way to keep it full?", frames, [frames / 2, frames * 8, frames / 8], f"The pipe holds {rate} Mbps × {delay} ms = {rate * delay} kilobits, and a frame is {text(F(frame * 8, 1000))} kilobits.")


def loss_bits(data: str, even: bool = True) -> Row:
    ones = data.count("1")
    bit = str(ones % 2) if even else str(1 - ones % 2)
    return CN, f"Parity for {data}", E, f"What is sent for {data} with one even parity bit added at the end?", data + bit, [data + str(1 - int(bit)), bit + data[::-1], data + bit + bit], f"There are {ones} ones. The extra bit makes the number of ones even."


CN_ROWS: list[Row] = [
    *(hosts(v) for v in (26, 28, 30, 23)),
    *(mask(v) for v in (20, 26, 29)),
    network_of("192.168.10.77", 27),
    network_of("10.0.0.200", 26),
    network_of("172.16.5.130", 25),
    broadcast_of("192.168.1.70", 26),
    broadcast_of("10.1.1.45", 28),
    same_network("192.168.4.20", ["192.168.4.62", "192.168.4.65", "192.168.5.20", "192.168.4.130"], 26),
    same_network("10.8.3.100", ["10.8.3.127", "10.8.3.128", "10.8.3.60", "10.8.4.100"], 27),
    split_network(24, 4),
    split_network(24, 6),
    split_network(16, 30),
    send_time(500, 100),
    send_time(1500, 10),
    link_use(10, 20),
    link_use(2, 9),
    window_for(100, 20, 1250),
    loss_bits("1011001"),
    loss_bits("1010111"),
]  # fmt: skip

ROWS = [*OS_ROWS, *CN_ROWS]
