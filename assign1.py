location = input("Enter a location A or B: ")
room1 = input("Enter room1 is dirty or clean: ") 
room2 = input("Enter room2 is dirty or clean: ")


flag1 = False
flag2 = False

while True:
    if location == "A":
        if room1 == "dirty":
            print("Clean Room 1")
            room1 = "clean"
        else:
            print("Room 1 is already clean")
            flag1 = True

            if flag2:
                print("All rooms are clean")
                break

            print("Move to right room")
            location = "B"

    elif location == "B":
        if room2 == "dirty":
            print("Clean Room 2")
            room2 = "clean"
        else:
            print("Room 2 is already clean")
            flag2 = True

            if flag1:
                print("All rooms are clean")
                break

            print("Move to left room")
            location = "A"
    


