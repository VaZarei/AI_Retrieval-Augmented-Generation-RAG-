def get_batches(file_generator, batch_size):
    """
    Makink batch of generators to keep performance of the memory
    """

    batch = []
    for file in file_generator:
        batch.append(file)
        if len(batch)==batch_size:
            yield batch
            batch = []

    if batch:
        yield batch



# def file_gen():
#     nums = list(range(15_000_000))
#     for i in nums:
#         yield i

# generator = iter(file_gen)
# print((file_gen))
# # print(list(get_batches(file_gen, batch_size=1000)))


# def get_batches(file_generator, batch_size):
#     """
#     Streaming batch generator (memory efficient)
#     """

#     # ---- normalize input ----
#     if isinstance(file_generator, dict):
#         file_generator = [file_generator]

#     batch = []

#     for file in file_generator:
#         batch.append(file)

#         if len(batch) == batch_size:
#             yield batch
#             batch = []

#     if batch:
#         yield batch