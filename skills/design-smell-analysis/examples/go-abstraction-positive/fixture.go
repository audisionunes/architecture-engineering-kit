package fixture

type Sender interface { Send(string) };
 type Wrapper struct { inner Sender }; func (w Wrapper) Send(s string) { w.inner.Send(s) }
