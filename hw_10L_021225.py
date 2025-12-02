#banking bot

import telebot

token = ""
bot = telebot.TeleBot(token)

user_states = {}
pin_attempts = {}
user_pin = "123"
user_balance = 1000
operation_history = []
main_menu = ("1: balance", "2: take off money", "3: replenish count", "4: operation history", "q: quit")

STATE_BLOCKED = -1
STATE_START = 0
STATE_PIN_ENTRY = 1
STATE_MAIN_MENU = 2
STATE_SHOW_BALANCE = 3
STATE_TAKE_OFF_MONEY = 4
STATE_DEPOSIT_MONEY = 5
STATE_OPERATION_HISTORY = 6
STATE_DATA_ENTRY = 10

@bot.message_handler(commands=["start"])
def send_welcome(message):
    user_states[message.chat.id] = STATE_START
    bot.send_message(message.chat.id, f"Hey! Please enter your PIN.")
    user_states[message.chat.id] = STATE_PIN_ENTRY
    pin_attempts[message.chat.id] = 3

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_PIN_ENTRY)
def handle_pin_entry(message):
    entered_pin = message.text

    if  entered_pin == user_pin:
        bot.send_message(message.chat.id, f"PIN is correct!")
        ui = telebot.types.ReplyKeyboardMarkup(True)
        ui.add(*main_menu)
        bot.send_message(message.chat.id, f"What do ya want?", reply_markup=ui)
        user_states[message.chat.id] = STATE_MAIN_MENU
    elif pin_attempts[message.chat.id] == 0:
         bot.send_message(message.chat.id, f"Card blocked, get off")
         user_states[message.chat.id] = STATE_BLOCKED
         return
    else:
        bot.send_message(message.chat.id, f"Incorrect PIN.Try again. You have {pin_attempts[message.chat.id]} attempts left.")
        pin_attempts[message.chat.id] -= 1

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_DATA_ENTRY)
def handle_data_entry(message):
    global user_balance, operation_history
    entry_data = message.text
    if entry_data == "q":
        bot.send_message(message.chat.id, f"Bye!")
        user_states[message.chat.id] = STATE_BLOCKED
        return #why without return I can call "2: take off money", "3: replenish count"??
    try:
        if user_states[message.chat.id] == STATE_TAKE_OFF_MONEY:
            if float(entry_data) <= 0:
                bot.send_message(message.chat.id, f"Do ya want take or get money?")
                user_states[message.chat.id] = STATE_MAIN_MENU
            elif float(entry_data) >= user_balance:
                bot.send_message(message.chat.id, f"You don't have enough money! You need {float(entry_data) - user_balance} more.")
                user_states[message.chat.id] = STATE_MAIN_MENU
            else:
                user_balance -= float(entry_data)
                bot.send_message(message.chat.id, f"Got it, now you have {user_balance:.2f} money!")
                operation_history.append(f"Withdraw: {entry_data}")

        if user_states[message.chat.id] == STATE_DEPOSIT_MONEY:
            if float(entry_data) <= 0:
                bot.send_message(message.chat.id, f"Do ya want take or get money?")
                user_states[message.chat.id] = STATE_MAIN_MENU
            else:
                user_balance += float(entry_data)
                bot.send_message(message.chat.id, f"Got it, now you have {user_balance:.2f} money!")
                operation_history.append(f"Deposit: {entry_data}")
    except ValueError:
        bot.send_message(message.chat.id, f"Incorrect data. Try again.")

    user_states[message.chat.id] = STATE_MAIN_MENU

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_MAIN_MENU and message.text == "1: balance")
def handle_show_balance(message):
    balance = user_balance
    bot.send_message(message.chat.id, f"Your current balance is: {balance:.2f}")

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_MAIN_MENU and message.text == "2: take off money")
def handle_take_off_money(message):
    bot.send_message(message.chat.id, f"How many money do you want to take off?")
    user_states[message.chat.id] = STATE_TAKE_OFF_MONEY
    bot.register_next_step_handler(message, handle_data_entry)

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_MAIN_MENU and message.text == "3: replenish count")
def handle_deposit_money(message):
    bot.send_message(message.chat.id, f"How many money do you want to deposit?")
    user_states[message.chat.id] = STATE_DEPOSIT_MONEY
    bot.register_next_step_handler(message, handle_data_entry)

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_MAIN_MENU and message.text == "4: operation history")
def handle_history(message):
    if not operation_history:
        bot.send_message(message.chat.id, "No operations recorded yet.")
    else:
        history_text = "\n".join(operation_history)
        bot.send_message(message.chat.id, f"Operation History:\n{history_text}")

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == STATE_MAIN_MENU and message.text == "q: quit" or message.text == "q")
def handle_deposit_money(message):
    bot.send_message(message.chat.id, f"Bye!")
    user_states[message.chat.id] = STATE_BLOCKED

bot.polling()