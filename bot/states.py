from aiogram.fsm.state import StatesGroup, State

class OrderFSM(StatesGroup):
    name = State()
    description = State()
    budget = State()
    contact = State()
    comment = State()
    
class PriceAdminFSM(StatesGroup):
    title = State()
    description = State()
    
class ExampleAdminFSM(StatesGroup):
    title = State()
    description = State()
    link = State()
