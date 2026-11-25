import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;

public class C03 {
    static final class Item {
        final String descricao;
        final BigDecimal preco;
        final int quantidade;

        Item(String descricao, String preco, int quantidade) {
            if (descricao == null || descricao.isBlank() || quantidade < 1) {
                throw new IllegalArgumentException("Item invalido");
            }
            BigDecimal valor = new BigDecimal(preco);
            if (valor.signum() < 0) {
                throw new IllegalArgumentException("Preco negativo");
            }
            this.descricao = descricao;
            this.preco = valor;
            this.quantidade = quantidade;
        }

        BigDecimal subtotal() {
            return preco.multiply(BigDecimal.valueOf(quantidade));
        }
    }

    static final class Compra {
        private final List<Item> itens = new ArrayList<>();

        void adicionar(Item item) {
            if (item == null) {
                throw new IllegalArgumentException("Item ausente");
            }
            itens.add(item);
        }

        BigDecimal total() {
            BigDecimal soma = BigDecimal.ZERO;
            for (Item item : itens) {
                soma = soma.add(item.subtotal());
            }
            return soma.setScale(2, RoundingMode.HALF_UP);
        }

        String recibo() {
            StringBuilder texto = new StringBuilder();
            for (Item item : itens) {
                texto.append(item.descricao).append(" x ")
                        .append(item.quantidade).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Compra compra = new Compra();
        compra.adicionar(new Item("Caderno", "12.50", 2));
        compra.adicionar(new Item("Caneta", "3.00", 3));
        System.out.println(compra.recibo());
    }
}
