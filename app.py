import streamlit as st
from datetime import date, datetime

st.title("Activity App")
locations = ['InfoHub', 'Field', 'Atrium', 'Other']
categories = ['Sports', 'Board/Card Games', 'Study/Homework', 'Other']

#create new activity button
if "NewActivity_click" not in st.session_state:
    st.session_state["NewActivity_click"] = False
NewActivity = st.button("+Create New Activity")
if NewActivity:
    st.session_state["NewActivity_click"] = True

def NewNameCheck(NewName):
    if NewName.strip() == "":
        st.caption("error: text input required!")
        return False
    if len(NewName) > 30:
        st.caption("error: name max 30 char")
        return False
    return True
def NewDateTimeCheck(NewDate, NewTime):
    #date input val
    NewDate = NewDate.strip()
    NewTime = NewTime.strip()
    monthlist = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    today = date.today()
    current_time = datetime.now().time()
    if today.year % 4 == 0:
        monthlist[1] = 29
    if NewDate == "":
        st.caption("error: date input required!")
        return False
    if len(NewDate) != 5:
        st.caption("error: date must be in format DD/MM, eg 17/04, year is assumed to be current year")
        return False
    if NewDate[2] != "/":
        st.caption("error: date must be in format DD/MM, eg 17/04, year is assumed to be current year")
        return False
    if not NewDate[0:2].isdigit():
        st.caption("error: date must be in format DD/MM, eg 17/04, year is assumed to be current year")
        return False
    if not NewDate[3:5].isdigit():
        st.caption("error: date must be in format DD/MM, eg 17/04, year is assumed to be current year")
        return False
    day = int(NewDate[0:2])
    month = int(NewDate[3:5])
    if month < today.month or month > 12:
        st.caption("error: month does not exist/month cannot be past")
        return False
    if (month == today.month and day < today.day) or day < 1 or day > monthlist[month - 1]:
        st.caption("error: day does not exist/day cannot be past")
        return False
    
    #time input val
    if NewTime == "":
        st.caption("error: time input required!")
        return False
    if len(NewTime) != 5:
        st.caption("error: time must be in format 24hr HH:mm, eg 15:45")
        return False
    if not NewTime[0:2].isdigit():
        st.caption("error: time must be in format 24hr HH:mm, eg 15:45")
        return False
    if not NewTime[3:5].isdigit():
        st.caption("error: time must be in format 24hr HH:mm, eg 15:45")
        return False
    if NewTime[2] != ":":
        st.caption("error: time must be in format 24hr HH:mm, eg 15:45")
        return False
    hr = int(NewTime[0:2])
    min = int(NewTime[3:5])
    if (day == today.day and month == today.month and hr < current_time.hour) or hr < 0 or hr > 23:
        st.caption("error: hour does not exist/hour cannot be past")
        return False
    if (day == today.day and month == today.month and hr == current_time.hour and min < current_time.minute) or min < 0 or min > 59:
        st.caption("error: minute does not exist/hour cannot be past")
        return False
    return True
def NewAboutCheck(NewAbout):
    if len(NewAbout) > 100:
        st.caption("error: about max 100 char")
        return False
    return True
def MultiChoiceCheck(NewLocation, NewCat):
    if not NewLocation:
        st.caption("error: location required, if other select 'Other'")
        return False
    if not NewCat:
        st.caption("error: category required, if other select 'Other'")
        return False
    return True

        
#pop up for user to fill in activity details
if st.session_state["NewActivity_click"]:
    NewName = st.text_input("New Activity Name: (max 30 char)")
    NewDate = st.text_input("New Activity Date: (DD/MM, eg 17/04, year is assumed to be current year)")
    NewTime = st.text_input("New Activity Time: (24hr HH:mm, eg 15:45)")
    NewAbout = st.text_input("More About This Activity: (Optional, max 100 char)")
    NewLocation = st.pills("Location:", locations)
    NewCat = st.pills("Category:", categories)
    Submit = st.button("Create Activity 👍")
    if Submit:
        newActivityInputVal = [NewNameCheck(NewName), NewDateTimeCheck(NewDate,NewTime), NewAboutCheck(NewAbout), MultiChoiceCheck(NewLocation,NewCat)]
        newActivityCorrect = all(newActivityInputVal)
        if newActivityCorrect:
            st.session_state["NewActivity_click"] = False
            st.rerun()
