import java.util.List;

public class C15 {
    interface Bebida {
        int preco();
        String descricao();
    }
    static final class Cafe implements Bebida {
        public int preco() {
            return 400;
        }
        public String descricao() {
            return "Café";
        }
    }
    static final class Cha implements Bebida {
        public int preco() {
            return 300;
        }
        public String descricao() {
            return "Chá";
        }
    }
    static final class Pedido {
        private final Bebida bebida;
        private final int leite;
        private final int chocolate;
        Pedido(Bebida bebida, int leite, int chocolate) {
            if (leite < 0 || chocolate < 0) throw new IllegalArgumentException();
            this.bebida = bebida;
            this.leite = leite;
            this.chocolate = chocolate;
        }
        int preco() {
            return bebida.preco() + leite * 80 + chocolate * 120;
        }
        String descricao() {
            String texto = bebida.descricao();
            for (int i = 0; i < leite; i++) texto += " + leite";
            for (int i = 0; i < chocolate; i++) texto += " + chocolate";
            return texto;
        }
        String recibo() {
            return descricao() + " = " + preco() + " centavos";
        }
    }
    public static void main(String[] args) {
        List<Pedido> pedidos = List.of(new Pedido(new Cafe(), 1, 2),
                new Pedido(new Cha(), 0, 1), new Pedido(new Cafe(), 0, 0));
        int total = 0;
        for (Pedido pedido : pedidos) {
            System.out.println(pedido.recibo());
            total += pedido.preco();
        }
        System.out.println("Total: " + total);
    }
}
