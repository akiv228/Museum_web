```mermaid
---
title: Музейная система управления
---
classDiagram

class Position {
    title : String
    salary : Decimal
    description : Text
}

class Employee {
    last_name : String
    first_name : String
    middle_name : String
    birth_date : Date
    phone : String
    email : String
    hired_at : Date
}

class Visitor {
    last_name : String
    first_name : String
    birth_date : Date
    phone : String
}

class ArtType {
    name : String
    description : Text
}

class Hall {
    number : int
    name : String
    floor : int
    area : Decimal
}

class Exhibit {
    name : String
    author : String
    description : Text
    received_at : Date
    created_year : int
}

class Exhibition {
    title : String
    start_date : Date
    end_date : Date
    price_adult : Decimal
    price_child : Decimal
}

class Exposition {
    title : String
    description : Text
    price_adult : Decimal
    price_child : Decimal
}

class PromoCode {
    code : String
    discount_percent : int
    valid_from : Date
    valid_to : Date
}

class Ticket {
    visit_date : Date
    price : Decimal
    day_type : String
    age_group : String
}

class Excursion {
    code : String
    name : String
    group_size : int
    price : Decimal
}


Position "1" --> "0..*" Employee : has

Hall "1" --> "0..*" Employee : works_in

ArtType "1" --> "0..*" Exhibit : type
Hall "1" --> "0..*" Exhibit : размещён

Employee "1" --> "0..*" Exhibit : curator

Exhibit "0..*" --> "0..*" Exhibition : includes
Hall "0..*" --> "0..*" Exhibition : held_in

Exhibit "0..*" --> "0..*" Exposition : includes
Hall "0..*" --> "0..*" Exposition : located_in

Visitor "1" --> "0..*" Ticket : buys
PromoCode "1" --> "0..*" Ticket : applies

Exhibition "1" --> "0..*" Ticket : ticket_for
Exposition "1" --> "0..*" Ticket : ticket_for
Excursion "1" --> "0..*" Ticket : ticket_for

Employee "1" --> "0..*" Excursion : guide
Exhibition "1" --> "0..*" Excursion : related_to
Exposition "1" --> "0..*" Excursion : related_to