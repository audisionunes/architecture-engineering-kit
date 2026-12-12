package fixture

type Sender interface { Send(string) }; func Deliver(s Sender) { s.Send("ok") }
